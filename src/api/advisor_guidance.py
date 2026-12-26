"""Answer supported questions using the public Catalog and deterministic Core."""

from dataclasses import dataclass
from typing import TYPE_CHECKING
import re

from src.core.academic_rules import load_academic_rules
from src.advisor_stream import check_cancelled, publish_verified
from src.core.alternatives import find_alternatives
from src.core.catalog import load_catalog
from src.core.checker import check_eligibility
from src.knowledge.academic_request import academic_operation, academic_text
from src.knowledge.course_matcher import find_course_mentions

if TYPE_CHECKING:
    from src.knowledge.rg08_web_release import Presentation


_PREREQUISITES = (
    r"\bprerequisites?\b|\bwhat am i missing\b|requires? before|before (?:i |taking)|متطلب|شو ناقصني|لازم.*قبل|مخلص قبل|"
    r"\bwhat does (?:it|this course) depend on\b|(?:شو|ما) (?:اللي |الذي )?(?:بتعتمد|تعتمد) عليه"
)
_DEPENDENTS = (
    r"\bunlocks?\b|\bdependents?\b|\b(?:courses?|modules?)\b.{0,36}\b(?:depend on|rely on|(?:need|require) (?:it|this))\b|"
    r"بتفتح|بتنفتح|تنفتح|يفتح|تفتح|(?:مواد|مقررات).{0,35}(?:بتعتمد|تعتمد|يعتمد|مبنية) (?:عل[ىي](?:ها|ه)?|عليها|عليه)"
)
_INDIRECT = r"\bindirect\b|\btransitive\b|prerequisite chain|سلسلة|غير مباشر"
_CREDITS = r"\bcredits?\b|\bcredit hours?\b|كم ساع|ساعات"
_PASSED_HOURS = (
    r"\b(?:my|reported) (?:completed |earned |passed )?credit(?: hours|s)\b|"
    r"\bcredit(?: hours|s)\b.{0,30}\bi (?:have )?(?:earned|passed|completed)\b|"
    r"\b(?:earned|passed|completed) credit(?: hours|s) (?:do|have) i\b|ساع(?:ة|ات).{0,18}(?:ناجح|خلصت|معي)|(?:معي|خلصت).{0,18}ساع"
)
_CATEGORY = r"\bcategory\b|\btype of course\b|تصنيف|فئة"
_IDENTITY = r"\bcourse (?:code|id|number)\b|رقمها|رمزها|رقم المقرر|\bwhat about\b|وماذا عن|طيب و"
_COMPARE = r"\bcompare\b|\bdifference\b|\bversus\b|قارن|الفرق"
_ELIGIBILITY = r"\beligib|\bineligible\b|\bcan i (?:take|enroll|register)\b|\bwhy (?:can.t|am i)\b|conditions? (?:need|require) review|بقدر.*(?:انزل|اسجل)|اهلية|مؤهل|اسجلها|الشروط.{0,20}مراجعة"
_FINAL_SEMESTER = r"final semester|last semester|فصلي الاخير|الفصل الاخير"
_FIRST_TERM = r"\bnew student\b|\bfirst (?:semester|term)\b|طالب(?:ة)? جديد|اول فصل"
_PLANNING = r"\bplan(?:ning)?\b.{0,45}\b(?:semester|courses)\b|\bhelp me plan\b|\bplan my courses\b|اخطط|ارتب|خطط لمواد|تخطيط"
_PLAN_FEEDBACK = re.compile(
    r"(?:رايك|بتشوف|شو رايك|كيف شايف).{0,35}(?:اختيارات|اخترت|خطة|خطتي|المواد|الفصل|هسا|هلا|الان)"
    r"|\b(?:review|evaluate|thoughts on|what do you think of|how does|how is)\b.{0,45}"
    r"\b(?:my|the|these)\b.{0,22}\b(?:plan|selection|courses|schedule|choices)\b"
)
_CREDIT_TARGET = re.compile(r"(?<!\d)(\d{1,2})\s*[- ]?\s*(?:credit(?:s| hours?)?\b|ساع(?:ة|ات))")
_LOAD_REQUEST = re.compile(r"\b(?:plan|semester|term|schedule|build|suggest|recommend)\b|فصل|خطة|انزل|اسجل|اقترح")
_DIFFICULTY = re.compile(r"\b(?:easy|easier|hard|difficult|difficulty|workload|light)\b|صعب|سهل|خفيف|ضغط")
_INTRO = r"\b(?:what is|what does|how can).{0,36}\bregisterguard\b|ما هو registerguard|كيف.*registerguard"
_GREETING = re.compile(
    r"(?:(?:hello|hi|hey|مرحبا|اهلا|السلام عليكم|هلا)[!،,\s]*)?"
    r"(?:what can you (?:do|help me with)|how can you help(?: me)?|"
    r"(?:شو|ايش|كيف) (?:بتقدر|ممكن|تقدر) (?:تساعدني|تفيدني)(?: فيه| في ايش)?)?[؟?!\s]*"
)
_COMPLETED = r"\b(?:which|what|list|show).{0,32}(?:i completed|i have completed|have i completed|completed courses)\b|(?:شو|ما|اعرض|اذكر).{0,48}(?:مخلص(?!\s+قبل)|خلصت|اكملت|اتممت|المكتملة)"
_DESIRED = r"\b(?:which|what|list|show).{0,32}(?:i selected|did i select|desired courses|selected courses)\b|(?:شو|ما|اعرض|اذكر).{0,60}(?:اخترت|حاط|رغباتي|المرغوبة)"
_ALTERNATIVES = (
    r"\balternatives?\b|\b(?:courses|classes|modules)\b.{0,35}\b(?:recommend|suggest)\b|"
    r"\bwhat should i take\b|بديل|بدائل|(?:بتنصح|تنصح|اقترح).{0,30}(?:اخذ|انزل|مقررات|مواد)"
)
_HYPOTHETICAL = r"\bwhat if i (?:complete|pass)\b|\bif i (?:complete|pass)\b|(?:لو|اذا) (?:اكملت|خلصت|نجحت|اجتزت)"
_FACT_ASSERTION = (
    r"\bi (?:(?:have|haven.t|already|did not|didn.t|never) )?(?:complete[ds]?|pass(?:ed)?)\b|"
    r"\bi (?:am|have)\b.{0,35}(?:semester|credits)|انا.{0,35}(?:نجحت|خلصت|ساعات|فصل)|"
    r"(?:ما|مش) (?:خلصت|نجحت|اكملت)"
)
_LOGISTICS = (
    r"\b(?:available seats?|seat availability|room number|class schedule|timetable|instructor|teachers?|who teaches|tuition)\b"
    r"|\b(?:exam|midterm|final|test) (?:date|time|schedule)\b|\bwhen (?:is|are) (?:the )?(?:final |midterm )?exams?\b"
    r"|مقاعد|مدرس|جدول الدوام|رسوم|(?:موعد|متى|وقت).{0,24}(?:امتحان|اختبار)"
)
_SELECTED_REFERENCE = r"\b(?:this|selected) (?:course|module)\b|(?:هذا المقرر|هذه المادة|هاي المادة|هالمادة|هالمقرر)"
_FOLLOWUP = (
    rf"{_SELECTED_REFERENCE}|\b(?:its|that course|it|those)\b|"
    r"\bwhat am i missing\b|شو ناقصني|"
    r"(?:بتغطي|تغطي|بتشرح) (?:المادة|المقرر|المساق)(?![\w])|"
    r"^(?:شو|ايش) (?:بتغطي|بتدر.س)[؟?]?\s*$|"
    r"^\s*(?:طيب\s+)?و?كم\s+ساع(?:ة|ات)[؟?]?\s*$|"
    r"^\s*(?:طيب\s+)?(?:شو|ايش)\s+(?:هي\s+)?المهارات\s+(?:اللي\s+)?(?:بكتسبها|بتكتسبها|باكتسبها)[؟?]?\s*$|"
    r"(?:متطلباتها|متطلباته|ساعاتها|ساعاته|علاقتها|علاقته|رمزها|رمزه|رقمها|رقمه|فيها|فيه|عنها|عنه|منها|منه|اياها|بتفتحلي|بتفتحها|بتغطيها|بتغطيه|مهاراتها|مهاراته|كفاءاتها|كفاءاته|مواضيعها|مواضيعه|محاورها|محاوره|مخرجاتها|مخرجاته|نواتجها|نواتجه|اهدافها|اهدافه|عليها|عليه|تبعونها|تبعها|ساعة هي)"
)
_NEXT_PART = re.compile(
    r"[;؛\n]+|[?؟]\s+(?=(?:what |which |how |can i |does |شو |ما |كم |هل |كيف ))"
    r"|\s+(?:and\s+(?=(?:what|which|how many|can i|does)\b)|و(?=(?:شو|ما |كم|هل|كيف)))",
    re.IGNORECASE,
)


def _has(pattern: str, text: str) -> bool:
    return bool(re.search(pattern, text))


def normalize_question(question: str) -> str:
    return academic_text(question)


def asks_for_eligibility(question: str) -> bool:
    return _has(_ELIGIBILITY, normalize_question(question))


def refers_to_previous_course(question: str) -> bool:
    return _has(_FOLLOWUP, normalize_question(question))


def course_context(question: str, selected: str | None, previous: str | None) -> str | None:
    if selected and _has(_SELECTED_REFERENCE, normalize_question(question)):
        return selected
    return (previous if refers_to_previous_course(question) else None) or selected


def asks_for_content(question: str) -> bool:
    return academic_operation(question) is not None


def asks_for_logistics(question: str) -> bool:
    return _has(_LOGISTICS, normalize_question(question))


def split_question(question: str) -> list[str]:
    return [part.strip() for part in _NEXT_PART.split(question) if part.strip()]


def catalog_flags(text: str) -> dict[str, bool]:
    return {key: _has(pattern, text) for key, pattern in {
        "credits": _CREDITS, "category": _CATEGORY, "identity": _IDENTITY,
        "prerequisites": _PREREQUISITES, "dependents": _DEPENDENTS,
        "indirect": _INDIRECT, "compare": _COMPARE,
    }.items()}


def _say(arabic: bool, english: str, arabic_text: str) -> str:
    return arabic_text if arabic else english


@dataclass
class Guidance:
    kind: str
    text: str
    explicit_course: str | None = None
    clear_topic: bool = False
    pending_catalog: frozenset[str] = frozenset()
    presentation: 'Presentation | None' = None


class InvalidStudentPlan(ValueError):
    """The submitted snapshot contains invalid or unknown course references."""


def _labels(ids, courses, arabic: bool) -> str:
    return ", ".join(
        f'{courses[cid]["name_ar"] if arabic else courses[cid].get("name_en") or courses[cid]["name_ar"]} ({cid})'
        for cid in ids if cid in courses
    )


def _related(course_id, rules, reverse=False, indirect=False):
    index: dict[str, list[str]] = {}
    keys = ("required_course_id", "course_id") if reverse else ("course_id", "required_course_id")
    for rule in rules:
        if rule["review_status"] == "verified":
            index.setdefault(rule[keys[0]], []).append(rule[keys[1]])
    direct = sorted(set(index.get(course_id, [])))
    if not indirect:
        return direct
    seen = {course_id, *direct}
    ancestors = []
    pending = list(direct)
    while pending:
        for related in index.get(pending.pop(), []):
            if related not in seen:
                seen.add(related)
                ancestors.append(related)
                pending.append(related)
    return sorted(ancestors)


def _catalog_lines(ids, courses, rules, flags, arabic):
    for course_id in ids:
        course = courses[course_id]
        yield _labels([course_id], courses, arabic)
        if flags["credits"] or flags["compare"]:
            label = _say(arabic, "Recorded credits", "الساعات المعتمدة المسجلة")
            credits = course.get("credits")
            yield f'{label}: {credits if credits is not None else _say(arabic, "unknown", "غير معروفة")}.'
        if flags["category"] or flags["compare"]:
            category = course["category"]
            labels = {
                "university_required": "متطلبات الجامعة الإجبارية", "university_elective": "متطلبات الجامعة الاختيارية",
                "college_required": "متطلبات الكلية", "major_required": "متطلبات التخصص",
                "major_family_required": "متطلبات حزمة التخصص", "major_elective": "اختياري التخصص",
                "supporting_required": "متطلبات مساندة", "remedial": "استدراكي",
            }
            yield f'{_say(arabic, "Catalog category", "تصنيف الفهرس")}: {labels.get(category, category) if arabic else category.replace("_", " ")}.'
        complete = course.get("prerequisite_coverage_complete") and course["prerequisite_review_status"] == "verified"
        if flags["prerequisites"] or flags["compare"]:
            direct = _related(course_id, rules)
            if direct:
                yield f'{_say(arabic, "Verified direct prerequisites", "المتطلبات السابقة المباشرة الموثقة")}: {_labels(direct, courses, arabic)}.'
            elif complete:
                yield _say(arabic, "No prerequisites are recorded in the reviewed catalog.", "لا توجد متطلبات سابقة مسجلة في الفهرس المراجع.")
            if not complete:
                yield _say(arabic, "Prerequisite coverage is incomplete. More requirements may apply.", "تغطية المتطلبات السابقة غير مكتملة، وقد توجد متطلبات أخرى.")
        if flags["indirect"]:
            indirect = _related(course_id, rules, indirect=True)
            heading = _say(arabic, "Recorded indirect prerequisites", "المتطلبات السابقة غير المباشرة المسجلة")
            yield f'{heading}: {_labels(indirect, courses, arabic) or _say(arabic, "none found in the verified links", "لا يوجد ضمن الروابط الموثقة")}.'
        if flags["dependents"]:
            dependents = _related(course_id, rules, reverse=True)
            heading = _say(arabic, "Verified direct dependent courses", "المقررات التي تعتمد عليه مباشرة وفق الفهرس")
            yield f'{heading}: {_labels(dependents, courses, arabic) or _say(arabic, "none recorded", "لا يوجد مسجل")}.'


def _checked_plan(plan, courses):
    if plan is None:
        return None
    facts = plan.academic_context.model_dump(exclude_none=True, exclude_unset=True) if plan.academic_context else {}
    references = (
        plan.completed_course_ids + plan.desired_course_ids + facts.get("exempted_course_ids", [])
        + list(facts.get("department_approvals", {}))
    )
    if any(course_id not in courses for course_id in references):
        raise InvalidStudentPlan
    return plan.completed_course_ids, plan.desired_course_ids, facts


_CONDITIONS_AR = {
    "academic_context": "البيانات الدراسية", "course_review": "مراجعة المقرر",
    "prerequisite_coverage": "تغطية المتطلبات السابقة", "prerequisite_rule": "حكم المتطلب السابق",
    "missing_prerequisite": "المتطلبات السابقة", "completed_passed_credit_hours": "الساعات المكتملة والناجحة",
    "department_approval": "موافقة القسم", "final_semester": "الفصل الأخير",
    "placement_exam_score": "علامة امتحان المستوى", "placement_exam_exemption": "إعفاء امتحان المستوى",
    "major_elective_limit": "الحد الأقصى لمقررات اختياري التخصص",
}

_STATUS_AR = {
    "eligible": "مؤهل حسب القواعد المراجعة",
    "ineligible": "غير مؤهل حسب القواعد المراجعة",
    "already_completed": "المتطلب مستوفى",
    "needs_review": "تحتاج الأهلية إلى مراجعة",
}


def _core_lines(check, completed, courses, arabic, *, conditional=False):
    status = check["status"]
    if not arabic:
        prefix = "Conditional " if conditional else ""
        return f"{prefix}Core status: {status}.", f'{prefix}Core reason: {check["reason"]}'
    heading = "الأهلية في هذا الافتراض" if conditional else "نتيجة فحص الأهلية"
    if status == "eligible":
        reason = "متطلبات المقرر مستوفاة وفق البيانات التي شاركتها"
    elif status == "already_completed":
        reason = "أنهيت هذه المادة" if check["course_id"] in completed else "إعفاء امتحان المستوى يستوفي المتطلب"
    elif check["missing_prerequisites"]:
        reason = "المتطلبات السابقة الموثقة غير المستوفاة: " + _labels(check["missing_prerequisites"], courses, True)
    else:
        reasons = []
        for state, label in (("unknown", "شروط غير معروفة"), ("failed", "شروط أخرى غير مستوفاة")):
            names = dict.fromkeys(_CONDITIONS_AR.get(item["code"], "شروط المقرر")
                                  for item in check.get("unmet_conditions", []) if item["status"] == state)
            if names:
                reasons.append(f'{label}: {"، ".join(names)}')
        reason = "؛ ".join(reasons) or "راجع شروط المقرر في المخطط"
    return f"{heading}: {_STATUS_AR[status]}.", f"السبب: {reason}."


def _evaluate_plan(targets, completed, facts, courses, rules, arabic, include_alternatives, *, missing_only=False):
    academic_rules = load_academic_rules()
    checks = check_eligibility(completed, targets, courses, rules, academic_context=facts, academic_rules=academic_rules)
    if missing_only and not any(check["missing_prerequisites"] or check.get("unmet_conditions") for check in checks):
        yield _labels(targets, courses, arabic) + ": " + _say(arabic, "No missing prerequisites or unresolved conditions were reported for the shared requests.", "لم تظهر متطلبات سابقة ناقصة أو شروط معلقة في الطلبات المشتركة.")
    for check in checks:
        course = _labels([check["course_id"]], courses, arabic)
        status = check["status"]
        decision, reason = _core_lines(check, completed, courses, arabic)
        publish_verified(f"{course}: {decision} {reason}")
        yield f"{course}: {decision}"
        yield reason
        if status == "eligible":
            yield _say(arabic, "This is advisory, not official university registration approval.", "هذه نتيجة استشارية وليست موافقة تسجيل رسمية من الجامعة.")
            continue
        if status == "already_completed" and check["course_id"] not in completed:
            yield f'{course}: ' + _say(arabic,
                "A reviewed placement exemption satisfies this requirement. It adds no passed credit hours.",
                "يحقق إعفاء موثق من امتحان المستوى هذا المتطلب ولا يضيف ساعات ناجحة.")
            continue
        if check["missing_prerequisites"] and not arabic:
            heading = _say(arabic, "Missing verified prerequisites", "المتطلبات السابقة الموثقة غير المستوفاة")
            yield f'{heading}: {_labels(check["missing_prerequisites"], courses, arabic)}.'
        if check.get("unmet_conditions") and (not arabic or check["missing_prerequisites"]):
            issues = [item for item in check["unmet_conditions"] if item["code"] != "missing_prerequisite"]
            for issue_status, heading in (
                ("unknown", _say(arabic, "Unknown conditions", "شروط غير معروفة")),
                ("failed", _say(arabic, "Other unmet conditions", "شروط أخرى غير مستوفاة")),
            ):
                names = dict.fromkeys(
                    _CONDITIONS_AR.get(item["code"], "شروط المقرر") if arabic else item["code"].replace("_", " ")
                    for item in issues if item["status"] == issue_status
                )
                if names:
                    yield f'{heading}: {", ".join(names)}.'
    if include_alternatives:
        yield from _recommendations(targets, completed, facts, courses, rules, arabic, explain_gaps=True)


def _recommendations(desired, completed, facts, courses, rules, arabic, *, explain_gaps=False):
    blocked = check_eligibility(completed, desired, courses, rules, academic_context=facts)
    missing = {cid for row in blocked for cid in row["missing_prerequisites"]}
    # Check missing prerequisites first, then fill the remaining slots from Core.
    candidates = sorted(missing - set(completed) - set(desired))
    options = []
    for cid in candidates:
        row = check_eligibility(completed, [*desired, cid], courses, rules, academic_context=facts)[-1]
        if row["status"] == "eligible":
            options.append(row)
        if len(options) == 3:
            break
    if len(options) < 3:
        options.extend(find_alternatives(completed, desired, courses, rules, academic_context=facts))
    options = list({row["course_id"]: row for row in options}.values())[:3]
    if not options:
        yield _say(arabic, "No additional options found under the reviewed rules.", "لم توجد خيارات إضافية وفق القواعد المراجعة.")
        return
    yield _say(arabic, "Options to review in the planner", "خيارات للمراجعة في المخطط") + ":"
    for item in options:
        course_id = item["course_id"]
        label = _labels([course_id], courses, arabic)
        hours = courses[course_id].get("credits")
        if hours is not None:
            label += _say(arabic, f" — {hours} credits", f" — الساعات المعتمدة المسجلة: {hours}")
        direct = _related(course_id, rules)
        if course_id in missing and not explain_gaps:
            reason = _say(arabic, "This covers a missing prerequisite in your selected courses",
                          "هالمادة بتغطي واحد من المتطلبات السابقة الناقصة في اختياراتك")
        elif course_id in missing:
            targets = [row["course_id"] for row in blocked if course_id in row["missing_prerequisites"]]
            reason = _say(arabic, "Completing it would cover a missing prerequisite for ",
                          "إذا أنهيتها بتستوفي متطلبًا ناقصًا لمادة ") + _labels(targets, courses, arabic)
        elif direct and set(direct) <= set(completed):
            reason = _say(arabic, "You already completed ", "من المتطلبات السابقة اللي خلّصتها: ") + _labels(direct, courses, arabic)
        elif direct:
            reason = _say(arabic, "The plan satisfies the prerequisite check for ",
                          "خطتك تستوفي فحص المتطلبات السابقة لمادة ") + _labels(direct, courses, arabic)
        else:
            reason = _say(arabic, "No direct prerequisites are recorded for this course",
                          "ما إلها متطلبات سابقة مباشرة مسجّلة في الفهرس")
        yield f"- {label}. {reason}."
    yield _say(arabic, "Each option passed the eligibility check separately with your current selections.",
               "كل خيار اجتاز فحص الأهلية على حدة مع المواد اللي اخترتها.")
    yield _say(arabic, "Review these options in the planner. Availability and registration are not confirmed.", "راجع هذه الخيارات في المخطط. هذا لا يؤكد توفر المقرر أو الموافقة على التسجيل.")


def _plan_feedback(completed, desired, facts, courses, rules, arabic, target):
    """Review the shared requests, then check any proposed additions together."""
    academic_rules = load_academic_rules()

    def check(ids):
        return check_eligibility(completed, ids, courses, rules, academic_context=facts, academic_rules=academic_rules)

    checks = check(desired)
    if target == 0:
        return [_say(arabic, "What credit target would you like me to check?", "كم ساعة تريد أن أفحص لك؟")]
    eligible = [row["course_id"] for row in checks if row["status"] == "eligible"]
    if not desired and target is None:
        return [_say(arabic, "Choose courses in the planner first, or tell me your target credits.",
                     "اختَر مواد في المخطط أولاً، أو أخبرني بعدد الساعات التي تريدها.")]
    lines = []
    if eligible:
        lines.append(_say(arabic, "You can consider these under the reviewed rules", "حسب القواعد المراجَعة، يمكنك التفكير في هذه المواد")
                     + ": " + _labels(eligible, courses, arabic) + ".")
        publish_verified(lines[-1])
    for row in checks:
        if row["status"] == "eligible":
            continue
        label = _labels([row["course_id"]], courses, arabic)
        if row["missing_prerequisites"]:
            reason = _say(arabic, "complete the prerequisite first", "أكمل المتطلب السابق أولاً")
            reason += " " + _labels(row["missing_prerequisites"], courses, arabic)
        else:
            reason = _say(arabic, "check the remaining conditions in the planner", "راجع الشروط المتبقية في المخطط")
        lines.append(f"- {label}: {reason}.")
        publish_verified(lines[-1])
    if target is None:
        return lines
    proposed = []
    hours = 0
    for cid in [*eligible, *sorted(set(courses) - set(desired) - set(completed))]:
        check_cancelled()
        credits = courses[cid].get("credits")
        if not credits or hours + credits > target:
            continue
        if all(row["status"] == "eligible" for row in check([*proposed, cid])):
            proposed.append(cid)
            hours += credits
        if hours == target:
            break
    lines.append(_say(arabic, f"Suggested load: {hours} of {target} requested credits.",
                      f"الحمل المقترح: {hours} من أصل {target} ساعة طلبتها."))
    for cid in proposed:
        lines.append(f"- {_labels([cid], courses, arabic)} — {courses[cid]['credits']} " + _say(arabic, "credits", "ساعات"))
    if hours < target:
        lines.append(_say(arabic, "I could not verify a full load for that target.", "لم أتمكن من التحقق من حمل كامل بهذا العدد."))
    lines.append(_say(arabic, "Check availability and the timetable before registering.", "تحقق من توفر المواد وجدولها قبل التسجيل."))
    return lines


def _hypothetical_changes(desired, completed, assumed, facts, courses, rules, arabic):
    targets = [cid for cid in desired if cid != assumed]
    targets.extend(cid for cid in _related(assumed, rules, reverse=True) if cid not in targets and cid not in completed)
    before = check_eligibility(completed, targets, courses, rules, academic_context=facts)
    after = check_eligibility(list(dict.fromkeys([*completed, assumed])), targets, courses, rules, academic_context=facts)
    yield _say(arabic, "Hypothetical only. The saved plan and credit hours are unchanged.", "هذا افتراض فقط. لم تتغير الخطة المحفوظة ولا الساعات المعتمدة.")
    changed = False
    for old, new in zip(before, after):
        satisfied = [cid for cid in old["missing_prerequisites"] if cid not in new["missing_prerequisites"]]
        if satisfied or old["status"] != new["status"]:
            changed = True
            label = _labels([new["course_id"]], courses, arabic)
            if satisfied:
                yield label + ": " + _say(arabic, "Would satisfy the prerequisite", "سيتم استيفاء المتطلب السابق") + " " + _labels(satisfied, courses, arabic) + "."
            decision, reason = _core_lines(new, completed, courses, arabic, conditional=True)
            yield decision if satisfied else f"{label}: {decision}"
            yield reason
    if not changed:
        yield _say(arabic, "No change was found for the desired courses.", "لم يتغير شيء للمقررات المرغوبة.")
    yield _say(arabic,
        "Any changed Core status is conditional. It is not the current plan result or official registration approval.",
        "أي تغيير في الأهلية هنا افتراضي ومشروط. لا يمثل نتيجة الخطة الحالية أو موافقة تسجيل رسمية.")


def render_catalog_request(course_id, courses, rules, fields, arabic) -> str:
    flags = {key: key in fields for key in catalog_flags("")}
    return "\n".join(_catalog_lines([course_id], courses, rules, flags, arabic))


def guidance(question, selected_course_id=None, previous_course_id=None, student_plan=None, *, intent=None) -> Guidance | None:
    parts = split_question(question)
    if intent is None and 1 < len(parts) <= 4:
        replies = []
        explicit_topic = None
        clear_topic = False
        pending_catalog = frozenset()
        for part in parts:
            reply = guidance(part, selected_course_id, previous_course_id, student_plan)
            replies.append(reply)
            if reply:
                pending_catalog |= reply.pending_catalog
            if reply and reply.explicit_course:
                explicit_topic = previous_course_id = selected_course_id = reply.explicit_course
                clear_topic = False
            elif reply and reply.kind == "answer" and refers_to_previous_course(part):
                selected_course_id = course_context(part, selected_course_id, previous_course_id)
            elif reply and reply.clear_topic:
                explicit_topic = previous_course_id = selected_course_id = None
                clear_topic = True
        if any(replies):
            arabic = bool(re.search(r"[\u0600-\u06ff]", question))
            pending = _say(arabic, "That part requires a separate question or remains under academic review.",
                           "هذا الجزء يحتاج إلى سؤال منفصل أو ما زال قيد المراجعة الأكاديمية.")
            kind = "answer" if any(reply and reply.kind == "answer" for reply in replies) else "clarification"
            lines = dict.fromkeys(line for reply in replies for line in (reply.text if reply else pending).splitlines())
            return Guidance(kind, "\n".join(lines), explicit_topic, clear_topic, pending_catalog)
    arabic = bool(re.search(r"[\u0600-\u06ff]", question))
    text = normalize_question(question)
    if text.strip("؟?! ") and _GREETING.fullmatch(text):
        return Guidance("answer", _say(
            arabic,
            "Hi! I can explain prerequisites, compare courses, or check your choices against the reviewed rules. Which course or plan would you like to discuss?",
            "أهلًا! بقدر أوضّح المتطلبات السابقة، أقارن بين مادتين، أو أراجع اختياراتك حسب القواعد الموثّقة. أي مادة أو خطة بدك نراجع؟",
        ))
    flags = catalog_flags(text)
    intro, planning, eligibility = (_has(pattern, text) for pattern in (_INTRO, _PLANNING, _ELIGIBILITY))
    eligibility |= intent == "eligibility"
    first_term = _has(_FIRST_TERM, text)
    planning |= intent == "planning" or (first_term and _has(r"محتار|انزل|ابدا|ساعد|recommend|where|start", text))
    load = _CREDIT_TARGET.search(text) if _LOAD_REQUEST.search(text) else None
    feedback = bool(_PLAN_FEEDBACK.search(text))
    if load:
        flags["credits"] = False
    if feedback or load:
        planning = True
    completed_request, desired_request, alternatives, hypothetical = (
        _has(pattern, text) for pattern in (_COMPLETED, _DESIRED, _ALTERNATIVES, _HYPOTHETICAL)
    )
    completed_request |= intent == "completed"
    desired_request |= intent == "desired"
    alternatives |= intent == "recommendations"
    if alternatives or hypothetical:
        completed_request = False
    if feedback:
        desired_request = False
    passed_hours = intent == "passed_hours" or _has(_PASSED_HOURS, text)
    if passed_hours:
        flags["credits"] = False
    plan_question = completed_request or desired_request or alternatives or hypothetical or passed_hours
    catalog_question = any(flags.values())
    if not (catalog_question or intro or planning or eligibility or plan_question or student_plan):
        return None
    courses, rules = load_catalog()
    plan = _checked_plan(student_plan, courses)
    if not (catalog_question or intro or planning or eligibility or plan_question):
        return None
    explicit, unknown, ambiguous = find_course_mentions(text, courses)
    if (feedback or load) and not (explicit or unknown or ambiguous or hypothetical or eligibility):
        if not plan:
            return Guidance("clarification", _say(arabic, "Share your plan so I can check your completed and desired courses.",
                                                   "شارك خطتك حتى أراجع المواد التي أكملتها والتي ترغب بدراستها."))
        lines = _plan_feedback(*plan, courses, rules, arabic, int(load[1]) if load else None)
        if _DIFFICULTY.search(text):
            lines.append(_say(arabic, "The catalog does not rate difficulty. Which subjects or workload do you prefer?",
                              "الفهرس لا يقيّم صعوبة المواد. أي مواد تفضّل، وكم وقتاً لديك للدراسة؟"))
        return Guidance("answer", "\n".join(lines), clear_topic=True)
    current = course_context(text, selected_course_id, previous_course_id)
    targets = explicit or ([current] if current in courses and not (unknown or ambiguous) else [])
    single_explicit = explicit[0] if len(explicit) == 1 and not (unknown or ambiguous) else None
    current_plan_prerequisite_check = bool(plan and flags["prerequisites"] and targets)
    lines = []
    if intro:
        lines.append(_say(arabic,
            "RegisterGuard helps you explore the reviewed pilot catalog and prerequisite tree, plan courses, and check eligibility using verified rules. It does not register courses.",
            "يساعدك RegisterGuard على استكشاف الفهرس التجريبي المراجع وشجرة المتطلبات وتخطيط المقررات وفحص الأهلية وفق قواعد موثقة. لا يسجّل المقررات."))
    if planning:
        lines.append(_say(arabic,
            "Mark completed courses, add desired courses in the planner, and run the eligibility check. Review prerequisites in the course tree.",
            "حدد مقرراتك المكتملة، ثم أضف المقررات المرغوبة في المخطط وشغّل فحص الأهلية. راجع المتطلبات السابقة في شجرة المقررات."))
        if first_term:
            lines.append(_say(arabic,
                "Start with requirements appropriate to your study plan. Add documented placement results or exemptions only if you have them.",
                "ابدأ بمتطلبات خطتك الدراسية. أدخل نتائج المستوى أو الإعفاءات الموثقة فقط إذا كانت لديك."))
            lines.append(_say(arabic,
                "Have you received placement results or documented exemptions? What credit load are you considering?",
                "هل صدرت نتائج امتحانات المستوى أو لديك إعفاءات موثقة؟ وكم ساعة تفكر أن تسجل؟"))
    if len(targets) > 6:
        return Guidance("clarification", _say(arabic, "Please ask about up to six courses at a time.", "اسأل عن ستة مقررات على الأكثر في كل رسالة."))
    if flags["compare"] and len(targets) < 2 and not (unknown or ambiguous):
        return Guidance("clarification", _say(arabic, "Which two courses do you want to compare?", "أي مقررين تريد مقارنتهما؟"))
    missing_plan = bool(flags["prerequisites"] and _has(r"\bmissing\b|ناقص", text))
    if catalog_question and targets and not missing_plan:
        lines.extend(_catalog_lines(targets, courses, rules, flags, arabic))
    if unknown or ambiguous:
        if unknown:
            lines.append(_say(arabic, "These IDs are not in the reviewed catalog", "هذه الرموز غير موجودة في الفهرس المراجع") + ": " + ", ".join(unknown) + ".")
        if ambiguous:
            lines.append(_say(arabic, "A course name matches more than one record. Which course do you mean?", "اسم المقرر يطابق أكثر من سجل. أي مقرر تقصد؟"))
    if eligibility and targets and _has(_FINAL_SEMESTER, text):
        final_semester = load_academic_rules().final_semester_course_ids
        for course_id in targets:
            if course_id in final_semester:
                lines.append(_labels([course_id], courses, arabic) + ": " + _say(arabic, "The reviewed rule requires final-semester status. If you are not in your final semester, that condition is unmet.", "يشترط الحكم المراجع أن تكون في فصلك الأخير. إذا لم تكن في الفصل الأخير فلا يتحقق هذا الشرط."))
        if plan is None and any(course_id in final_semester for course_id in targets):
            eligibility = False
    personalized = eligibility or plan_question or missing_plan or current_plan_prerequisite_check or (plan and planning)
    if personalized:
        if plan is None:
            if targets and eligibility:
                lines.append(_labels(targets, courses, arabic))
                for course_id in targets:
                    direct = _related(course_id, rules)
                    if direct:
                        lines.append(_say(arabic, "Verified prerequisite", "متطلب سابق موثق") + ": " + _labels(direct, courses, arabic) + ".")
            lines.append(_say(arabic, "Share your current plan or use the planner to check your completed courses and required academic facts.", "شارك خطتك الحالية أو استخدم المخطط لفحص المقررات المكتملة والبيانات الدراسية المطلوبة."))
        elif _has(_FACT_ASSERTION, text) and not (hypothetical or completed_request):
            lines.append(_say(arabic, "Update the shared plan to change a current fact, or ask a separate hypothetical question.", "حدّث الخطة المشتركة لتغيير معلوماتك الحالية، أو اطرح سؤالاً افتراضياً منفصلاً."))
        elif not (unknown or ambiguous):
            completed, desired, facts = plan
            if passed_hours:
                hours = facts.get("completed_passed_credit_hours")
                lines.append(_say(arabic, "Your reported completed and passed credit hours", "الساعات المكتملة والناجحة المصرح بها") + ": " + (
                    str(hours) if hours is not None else _say(arabic, "unknown. Enter the verified total in the planner", "غير معروفة. أدخل المجموع الموثق في المخطط")
                ) + ".")
            if completed_request:
                lines.append(_say(arabic, "Marked completed", "المقررات المحددة كمكتملة") + ": " + (_labels(completed, courses, arabic) or _say(arabic, "none", "لا يوجد")) + ".")
            if desired_request:
                lines.append(_say(arabic, "Selected desired courses", "المقررات المرغوبة المحددة") + ": " + (_labels(desired, courses, arabic) or _say(arabic, "none", "لا يوجد")) + ".")
            if hypothetical:
                assumptions = explicit
                if not explicit and not flags["prerequisites"] and refers_to_previous_course(text) and len(targets) == 1:
                    assumptions = targets
                if not explicit and flags["prerequisites"] and refers_to_previous_course(text) and len(targets) == 1:
                    target = courses[targets[0]]
                    if target["prerequisite_coverage_complete"] and target["prerequisite_review_status"] == "verified":
                        assumptions = _related(targets[0], rules)
                if len(assumptions) != 1:
                    return Guidance("clarification", _say(arabic, "Name one prerequisite you want to assume completed.", "اذكر مقرراً واحداً تريد افتراض إكماله."))
                lines.extend(_hypothetical_changes(desired, completed, assumptions[0], facts, courses, rules, arabic))
            elif alternatives and not (eligibility or missing_plan):
                lines.extend(_recommendations(desired, completed, facts, courses, rules, arabic,
                                              explain_gaps=not _has(r"بناء|خلصت|completed|finished", text)))
            elif eligibility or planning or missing_plan or current_plan_prerequisite_check:
                checked = targets or desired
                if checked or alternatives:
                    lines.extend(_evaluate_plan(checked, completed, facts, courses, rules, arabic, alternatives or planning, missing_only=missing_plan))
                else:
                    lines.append(_say(arabic, "Select a desired course in the planner or name one here.", "حدد مقرراً مرغوباً في المخطط أو اذكره هنا."))
    if (catalog_question or eligibility) and not targets and not (plan and (eligibility or missing_plan)) and not (unknown or ambiguous):
        lines.append(_say(arabic, "Which course do you mean? A name or seven-digit ID works.", "أي مقرر تقصد؟ يمكنك ذكر اسمه أو رمزه المكوّن من سبعة أرقام."))
    if asks_for_content(text) and lines:
        lines.append(_say(arabic, "Syllabus content and citations remain under academic review.", "محتوى المقرر والاستشهادات قيد المراجعة الأكاديمية."))
    if _has(_LOGISTICS, text) and lines:
        lines.append(_say(arabic, "Live registration, schedules, and seats are outside this tool.", "التسجيل الفعلي والجداول والمقاعد خارج نطاق الأداة."))
    if not lines:
        return None
    kind = "clarification" if (unknown or ambiguous or (catalog_question and not targets and not (plan and missing_plan)) or (personalized and plan is None)) else "answer"
    pending = frozenset(key for key, value in flags.items() if value) if (
        catalog_question and not targets and not (personalized or planning or plan_question)
    ) else frozenset()
    return Guidance(kind, "\n".join(lines), single_explicit, bool(len(explicit) > 1 or unknown or ambiguous), pending)
