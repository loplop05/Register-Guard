"""Deterministic Student Advisor rendering and safe fallback behavior."""

import re

from src.agent.advisor_validation import (
    build_audit_report_from_state,
    parse_catalog_tool_results,
)
from src.agent.freshness import has_fresh_core_context
from src.agent.state import AdvisorState
from src.contracts import AuditReport, Course, CourseCheck, Prerequisite
from src.core.catalog import CatalogValidationError, load_catalog


_CATEGORY_LABELS = {
    "college_required": "متطلب كلية إجباري",
    "major_elective": "متطلب تخصص اختياري",
    "major_family_required": "متطلب إجباري ضمن عائلة التخصص",
    "major_required": "متطلب تخصص إجباري",
    "remedial": "مادة استدراكية",
    "supporting_required": "متطلب مساند إجباري",
    "university_elective": "متطلب جامعة اختياري",
    "university_required": "متطلب جامعة إجباري",
}

_CORE_REASON_TRANSLATIONS = {
    "Course ID must be a seven-digit string.": (
        "رمز المادة يجب أن يتكوّن من سبعة أرقام."
    ),
    "Course is already in the completed-course list.": (
        "المادة موجودة مسبقاً ضمن قائمة المواد المكتملة."
    ),
    "Course is not present in the reviewed pilot catalog.": (
        "المادة غير موجودة في الكتالوج التجريبي الذي تمت مراجعته."
    ),
    "Course record has not been fully reviewed.": (
        "سجل المادة لم تكتمل مراجعته بعد."
    ),
    "Completed and passed credit hours are required for this course.": (
        "لازم نعرف عدد الساعات المكتملة والناجحة للتحقق من شرط هذه المادة."
    ),
    "Completed and passed credit hours must be a non-negative integer.": (
        "عدد الساعات المكتملة والناجحة لازم يكون عدداً صحيحاً غير سالب."
    ),
    "Department approval is required for this course.": (
        "موافقة القسم مطلوبة لهذه المادة ولم يتم تأكيدها."
    ),
    "Department approval status is required for this course.": (
        "لازم نعرف حالة موافقة القسم للتحقق من شرط هذه المادة."
    ),
    "This course may only be requested in the final semester.": (
        "هذه المادة يمكن طلبها في الفصل الأخير فقط."
    ),
    "Final-semester status is required for this course.": (
        "لازم نعرف إذا كان هذا فصلك الأخير للتحقق من شرط المادة."
    ),
    "Full prerequisite coverage for this course is not confirmed.": (
        "لم يتم تأكيد اكتمال تغطية المتطلبات السابقة لهذه المادة؛ "
        "لذلك لا يمكن تأكيد الأهلية حالياً."
    ),
    "At least one prerequisite rule is not fully reviewed.": (
        "يوجد شرط متطلب سابق واحد على الأقل لم تكتمل مراجعته."
    ),
    (
        "Multiple prerequisite rows are present, but their AND/OR "
        "relationship has not been explicitly verified."
    ): (
        "يوجد أكثر من متطلب سابق، لكن العلاقة بينها (AND/OR) "
        "لم يتم التحقق منها بشكل صريح."
    ),
    (
        "Course has confirmed complete coverage and no applicable "
        "prerequisite rule."
    ): (
        "تغطية المتطلبات مكتملة، ولا يوجد شرط متطلب سابق منطبق "
        "في البيانات المراجعة الحالية."
    ),
    "Prerequisite points to a course missing from the catalog.": (
        "المتطلب السابق يشير إلى مادة غير موجودة في الكتالوج الحالي."
    ),
}


def _load_courses_for_rendering() -> dict[str, Course]:
    """Return current Catalog courses, or an empty safe lookup on failure."""

    try:
        courses, _ = load_catalog()
    except (CatalogValidationError, OSError, ValueError):
        return {}
    return courses


def _course_label(course_id: str, courses: dict[str, Course]) -> str:
    course = courses.get(course_id)
    if course is None:
        return f"المادة ذات الرمز {course_id}"
    return f"{course['name_ar']} ({course_id})"


def _translate_core_reason(
    reason: str,
    courses: dict[str, Course],
) -> str:
    """Translate known Core reasons without asking an LLM to paraphrase them."""

    normalized = reason.strip()
    translated = _CORE_REASON_TRANSLATIONS.get(normalized)
    if translated is not None:
        return translated

    minimum_hours = re.fullmatch(
        r"At least (\d+) completed and passed credit hours are required\.",
        normalized,
    )
    if minimum_hours:
        return (
            "يلزم إكمال والنجاح في ما لا يقل عن "
            f"{minimum_hours.group(1)} ساعة معتمدة."
        )

    missing_prerequisite = re.fullmatch(
        r"Missing verified prerequisite: ([0-9]{7})\.",
        normalized,
    )
    if missing_prerequisite:
        prerequisite_id = missing_prerequisite.group(1)
        return "المتطلب السابق الموثق غير مكتمل: " + _course_label(
            prerequisite_id,
            courses,
        ) + "."

    completed_prerequisite = re.fullmatch(
        r"Verified prerequisite completed: ([0-9]{7})\.",
        normalized,
    )
    if completed_prerequisite:
        prerequisite_id = completed_prerequisite.group(1)
        return "تم إكمال المتطلب السابق الموثق: " + _course_label(
            prerequisite_id,
            courses,
        ) + "."

    sentences = [
        sentence
        for sentence in re.split(r"(?<=\.)\s+", normalized)
        if sentence
    ]
    if len(sentences) > 1:
        return " ".join(
            _translate_core_reason(sentence, courses)
            for sentence in sentences
        )

    return f"النص التقني الموثوق من Core: {normalized}"


def _format_core_sources(check: CourseCheck) -> str:
    refs = list(dict.fromkeys(check["source_refs"]))
    if not refs:
        return ""
    return " المراجع المستخدمة في قرار Core: " + "، ".join(refs) + "."


def _format_course_prerequisites(
    course: Course,
    current_courses: dict[str, Course],
    prerequisites: list[Prerequisite],
) -> str:
    course_rules = [
        rule
        for rule in prerequisites
        if rule["course_id"] == course["course_id"]
    ]
    verified_rules = [
        rule for rule in course_rules if rule["review_status"] == "verified"
    ]
    unreviewed_rules = [
        rule
        for rule in course_rules
        if rule["review_status"] == "needs_review"
    ]
    sections: list[str] = []

    if verified_rules:
        sections.append(
            "المتطلبات السابقة الموثقة: "
            + "، ".join(
                _course_label(
                    rule["required_course_id"],
                    current_courses,
                )
                for rule in verified_rules
            )
            + "."
        )
        sections.append(
            "مراجع المتطلبات: "
            + "، ".join(
                dict.fromkeys(rule["source_ref"] for rule in verified_rules)
            )
            + "."
        )

    if unreviewed_rules:
        sections.append(
            "علاقات متطلبات تحتاج مراجعة: "
            + "، ".join(
                _course_label(
                    rule["required_course_id"],
                    current_courses,
                )
                for rule in unreviewed_rules
            )
            + "."
        )

    coverage_complete = bool(
        course.get("prerequisite_coverage_complete", False)
    )
    if not coverage_complete:
        sections.append(
            "تغطية المتطلبات غير مكتملة؛ قد توجد متطلبات أو شروط إضافية "
            "غير موثقة حالياً."
        )
    elif not course_rules:
        sections.append(
            "لا توجد علاقات متطلبات مسجلة ضمن التغطية المراجعة الحالية؛ "
            "هذا وصف للبيانات الحالية وليس ضماناً رسمياً للتسجيل."
        )

    if course["prerequisite_review_status"] == "needs_review":
        sections.append("حالة مراجعة متطلبات المادة تحتاج مراجعة.")

    if not sections:
        return "معلومات المتطلبات السابقة غير متاحة بشكل مؤكد حالياً."
    return " ".join(sections)


def format_course_prerequisites(course: Course) -> str:
    """Render reviewed prerequisite data without inferring from absent rows."""

    try:
        current_courses, prerequisites = load_catalog()
    except (CatalogValidationError, OSError, ValueError):
        return "تعذر التحقق من بيانات المتطلبات السابقة حالياً."

    current_course = current_courses.get(course["course_id"])
    if current_course != course:
        return "تعذر التحقق من حداثة بيانات المتطلبات السابقة."

    return _format_course_prerequisites(
        current_course,
        current_courses,
        prerequisites,
    )


def format_course_information(course: Course) -> str:
    """Format verified Catalog fields without making an eligibility claim."""

    sections = [f"{course['name_ar']} ({course['course_id']})."]
    if course["credits"] is None:
        sections.append("الساعات المعتمدة غير موثقة حالياً.")
    else:
        sections.append(
            "الساعات المسجلة في بيانات الخطة الحالية: "
            f"{course['credits']} ساعات (للاسترشاد، وليست تأكيداً رسمياً)."
        )
    category = _CATEGORY_LABELS.get(course["category"])
    if category is None:
        sections.append(f"التصنيف المسجل: {course['category']}.")
    else:
        sections.append(f"التصنيف: {category}.")
    if course["review_status"] == "needs_review":
        sections.append("بيانات المادة تحتاج مراجعة.")
    if course["prerequisite_review_status"] == "needs_review":
        sections.append("تغطية المتطلبات السابقة تحتاج مراجعة.")
    sections.append(f"مرجع البيانات الحالي: {course['source_ref']}.")
    sections.append(format_course_prerequisites(course))
    return " ".join(sections)


def _format_course_check(
    check: CourseCheck,
    courses: dict[str, Course],
) -> str:
    course_id = check["course_id"]
    course_label = _course_label(course_id, courses)
    status = check["status"]
    if status == "eligible":
        answer = f"{course_label}: مؤهلة حسب نتيجة Core الحالية."
    elif status == "already_completed":
        answer = f"{course_label}: موجودة ضمن المواد المكتملة."
    elif status == "ineligible":
        answer = f"{course_label}: غير مؤهلة حالياً حسب نتيجة Core الحالية."
        if check["missing_prerequisites"]:
            answer += " المتطلبات الناقصة: " + "، ".join(
                _course_label(prerequisite_id, courses)
                for prerequisite_id in check["missing_prerequisites"]
            ) + "."
    elif status == "needs_review":
        answer = (
            f"{course_label}: تحتاج مراجعة، ولا يمكن تأكيد أهليتها حالياً."
        )
    else:
        raise ValueError(f"Unsupported Core decision status: {status!r}.")

    reason = check["reason"].strip()
    if reason:
        answer += " توضيح Core: " + _translate_core_reason(reason, courses)
    return answer + _format_core_sources(check)


def format_course_check(check: CourseCheck) -> str:
    """Format one deterministic Core decision without changing its status."""

    return _format_course_check(check, _load_courses_for_rendering())


def format_audit_report(report: AuditReport) -> str:
    """Format Core checks and Core-owned alternatives deterministically."""

    if not report["checks"]:
        return "لا توجد نتائج أهلية لعرضها حالياً."
    courses = _load_courses_for_rendering()
    sections = [
        _format_course_check(check, courses)
        for check in report["checks"]
    ]
    if report["alternatives"]:
        sections.append(
            "المواد البديلة حسب نتيجة Core: "
            + "، ".join(
                _course_label(item["course_id"], courses)
                for item in report["alternatives"]
            )
            + "."
        )
    return "\n".join(sections)


def render_validated_advisor_answer(state: AdvisorState) -> dict[str, object]:
    """Render only data that already passed the validation boundary."""

    if (
        state.get("advisor_status") != "ready"
        or state.get("advisor_draft") is None
    ):
        return {
            "advisor_status": "error",
            "advisor_draft": None,
            "answer": "تعذر تجهيز رد أكاديمي موثوق حالياً.",
            "advisor_error": "Cannot render before Advisor validation succeeds.",
        }

    intent = state.get("advisor_intent")
    operation_outcomes = list(state.get("course_operation_outcomes") or [])
    if any(outcome.get("status") != "ready" for outcome in operation_outcomes):
        return {
            "advisor_status": "error",
            "advisor_draft": None,
            "answer": "تعذر إكمال كل أجزاء الطلب بشكل موثوق.",
            "advisor_error": "One or more requested operations are incomplete.",
        }
    report = build_audit_report_from_state(state)
    if intent == "eligibility":
        return {
            "advisor_status": "ready",
            "answer": format_audit_report(report),
            "advisor_error": None,
        }

    if intent in {"course_information", "mixed"}:
        try:
            catalog_results = parse_catalog_tool_results(state)
        except ValueError:
            return {
                "advisor_status": "error",
                "advisor_draft": None,
                "answer": "تعذر تجهيز معلومات المادة بشكل موثوق.",
                "advisor_error": "Catalog rendering failed safely.",
            }
        if not catalog_results:
            return {
                "advisor_status": "error",
                "advisor_draft": None,
                "answer": "لا توجد معلومات مواد موثوقة لعرضها حالياً.",
                "advisor_error": "Validated response has no Catalog results.",
            }
        catalog_answer = "\n".join(
            format_course_information(course) for course in catalog_results
        )
        if intent == "course_information":
            return {
                "advisor_status": "ready",
                "answer": catalog_answer,
                "advisor_error": None,
            }
        return {
            "advisor_status": "ready",
            "answer": f"{format_audit_report(report)}\n{catalog_answer}",
            "advisor_error": None,
        }

    return {
        "advisor_status": "error",
        "advisor_draft": None,
        "answer": "تعذر تحديد نوع الرد الأكاديمي المطلوب.",
        "advisor_error": "Unsupported advisor intent.",
    }


def _format_current_catalog_results(state: AdvisorState) -> str | None:
    try:
        catalog_results = parse_catalog_tool_results(state)
    except ValueError:
        return None
    if not catalog_results:
        return None
    return "\n".join(format_course_information(course) for course in catalog_results)


def render_advisor_fallback(state: AdvisorState) -> dict[str, object]:
    """Return the narrowest safe answer after Advisor or Core failure."""

    intent = state.get("advisor_intent")
    warnings = list(state.get("warnings") or [])
    advisor_error = state.get("advisor_error")
    if advisor_error and advisor_error not in warnings:
        warnings.append(advisor_error)

    if (
        state.get("intake_status") == "needs_clarification"
        and state.get("clarification_question")
    ):
        return {
            "advisor_status": "not_run",
            "advisor_draft": None,
            "advisor_error": None,
            "answer": state["clarification_question"],
            "warnings": warnings,
        }

    if intent == "out_of_scope":
        return {
            "advisor_status": "not_run",
            "advisor_draft": None,
            "advisor_error": None,
            "answer": (
                "بقدر أساعدك بأسئلة أهلية المواد ومعلومات المواد "
                "ضمن نطاق RegisterGuard الحالي."
            ),
            "warnings": warnings,
        }

    if (
        intent in {"eligibility", "mixed"}
        and state.get("intake_status") == "needs_clarification"
        and state.get("clarification_question")
    ):
        return {
            "advisor_status": "not_run",
            "advisor_draft": None,
            "advisor_error": None,
            "answer": state["clarification_question"],
            "warnings": warnings,
        }

    if intent in {"eligibility", "mixed"} and has_fresh_core_context(state):
        sections = [format_audit_report(build_audit_report_from_state(state))]
        if intent == "mixed":
            sections.append(
                _format_current_catalog_results(state)
                or "تعذر التحقق من معلومات المادة من الـCatalog الحالي."
            )
        return {
            "advisor_status": "error",
            "advisor_draft": None,
            "answer": "\n".join(sections),
            "advisor_error": advisor_error,
            "warnings": warnings,
        }

    if intent == "course_information":
        catalog_answer = _format_current_catalog_results(state)
        if catalog_answer:
            return {
                "advisor_status": "error",
                "advisor_draft": None,
                "answer": catalog_answer,
                "advisor_error": advisor_error,
                "warnings": warnings,
            }

    if intent in {"eligibility", "mixed"}:
        answer = (
            "تعذر التحقق من أهلية المواد من نتيجة Core حديثة. "
            "ما بقدر أؤكد الأهلية حالياً."
        )
    elif intent == "course_information":
        answer = "تعذر التحقق من معلومات المادة من الـCatalog الحالي."
    else:
        answer = "تعذر تجهيز رد موثوق للطلب الحالي."

    return {
        "advisor_status": "error",
        "advisor_draft": None,
        "answer": answer,
        "advisor_error": advisor_error,
        "warnings": warnings,
    }
