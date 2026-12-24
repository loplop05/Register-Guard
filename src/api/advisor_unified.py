"""Bounded public Advisor composition using separate Catalog and evidence scopes."""
from __future__ import annotations

import re
from typing import Callable

from src.api.advisor_guidance import (
    Guidance, _catalog_lines, _checked_plan, _evaluate_plan, _labels, _related,
    catalog_flags, normalize_question,
)
from src.core.academic_rules import load_academic_rules
from src.core.checker import check_eligibility
from src.knowledge.advisor_topics import TOPICS, study_path, title_topics
from src.knowledge.rg08_web_release import Presentation
from src.knowledge import rg08_project_information
from src.knowledge.academic_request import AcademicOperation, academic_text

_COMPARE = re.compile(
    r"\bcompare\b|\bdifferences?\b|\bdiffer(?:ent|s)?\b|\bcontrast\b|\bversus\b|\bin common\b|\bsimilarities\b"
    r"|قارن|الفرق|اختلاف|بتختلف|بختلف|تختلف|اوجه الشبه"
)
_RELATION = re.compile(
    r"\b(?:relationship|complement)\b|\bhow (?:does|can|is|are)\b.{0,160}\b(?:support|help|prepare|relate|related|connected)\b"
    r"|\bexplain how\b.{0,130}\b(?:support|helps?|prepares?|relates?)\b"
    r"|علاق(?:ة|تها)|كيف.{0,100}(?:بتساعد|بتفيد|بساعد|بفيد)|(?:ليش|لماذا).{0,60}مهم"
)
_COMPARISON_PRONOUN = re.compile(
    r"\b(?:it|that course)\b|بينها وبين|بينه وبين|(?:كيف|شو|ايش)\s+(?:بتختلف|بختلف|تختلف)\s+عن\b"
)
_PAIR_FIT = re.compile(
    r"\bwhich (?:one|of (?:these|those))\b.{0,70}\b(?:fit|choose|take|better|suit)"
    r"|\bwhich (?:of (?:the|these|those) two(?: courses)? )?(?:fits?|suits?) (?:my|the) (?:plan|schedule)\b"
    r"|اي (?:وحدة|واحدة|مادة|مقرر).{0,60}(?:انسب|افضل|اختار|انزل|اخذ)"
)


def pair_fit_request(question: str) -> bool:
    return bool(_PAIR_FIT.search(normalize_question(question)))


def academic_relation_request(question: str) -> bool:
    return bool(_RELATION.search(normalize_question(question)))


def comparison_request(question: str) -> bool:
    return bool(_COMPARE.search(normalize_question(question)))


def comparison_courses(question: str, explicit: list[str], previous: str | None) -> tuple[str, ...]:
    if (len(explicit) == 1 and previous and previous not in explicit
            and _COMPARISON_PRONOUN.search(normalize_question(question))):
        return previous, explicit[0]
    return tuple(explicit)


def related_comparison(question: str, previous: str | None, courses, rules) -> str | None:
    if previous not in courses or not re.search(
        r"another (?:relevant |related )?course|مادة ثانية|مقرر مشابه|مادة مشابهة",
        normalize_question(question),
    ):
        return None
    linked = sorted(set(_related(previous, rules)) | set(_related(previous, rules, reverse=True)))
    if linked:
        return linked[0]
    topics = set(title_topics(courses[previous]))
    matching = sorted((len(topics.intersection(title_topics(course))), cid)
                      for cid, course in courses.items() if cid != previous)
    if matching and matching[-1][0]:
        return matching[-1][1]
    return None


def _say(arabic: bool, en: str, ar: str) -> str:
    return ar if arabic else en


def _profile_excerpts(presentation: Presentation | None, course_id: str, arabic: bool) -> list[str]:
    """Inline at most two scoped local extracts with their own validated locators."""
    if presentation is None or presentation.approved_sources is not None:
        return []
    academic = presentation.academic
    if academic["course_id"] != course_id or academic["scope"] != "local_pilot":
        return []
    references = academic["pilot_references"]
    lines = []
    for section in academic["sections"]:
        if not 20 <= len(section["text"]) <= 430:
            continue
        locators = []
        for number in section["references"]:
            if not 1 <= number <= len(references):
                return []
            locator = references[number - 1]
            pages = locator.get("recorded_original_pages") or [locator["recorded_original_page"]]
            caption = _say(
                arabic, f"project page {locator['active_page']}; recorded original page(s) ",
                f"صفحة نسخة المشروع {locator['active_page']}؛ الصفحات الأصلية المسجلة ",
            )
            locators.append(f"{locator['section']}, {caption}{', '.join(map(str, pages))}")
        lines.append(f'- {section["text"]} [{", ".join(locators)}]')
        if len(lines) == 2:
            break
    return lines


def _topic_labels(keys: tuple[str, ...], arabic: bool) -> str:
    return ", ".join(_say(arabic, TOPICS[key].en, TOPICS[key].ar) for key in keys)


def compare_courses(
    ids: tuple[str, ...], courses, rules, arabic: bool,
    local_content: Callable[[str], Presentation | None], *, relationship: bool = False,
    project_content: Callable[[str], list[str]] | None = None,
) -> Guidance:
    flags = catalog_flags("compare")
    lines = [_say(arabic, "Reviewed Catalog comparison", "مقارنة من الفهرس المراجع")]
    prerequisites = {cid: set(_related(cid, rules)) for cid in ids}
    documented = {}
    documented_text = {}
    for cid in ids:
        lines += ["", *_catalog_lines([cid], courses, rules, flags, arabic)]
        topics = title_topics(courses[cid])
        if topics:
            lines.append(_say(arabic, "Study areas suggested by the title", "مجالات دراسية يشير إليها الاسم")
                         + ": " + _topic_labels(topics, arabic) + ".")
        project = project_content(cid) if project_content else []
        display = _profile_excerpts(local_content(cid), cid, arabic) if not project else []
        if project:
            lines.append(_say(arabic, "Project Knowledge Base excerpts", "مقتطفات قاعدة معرفة المشروع"))
            lines.extend(project)
            excerpts = academic_text(" ".join(line.rsplit(" [", 1)[0] for line in project))
            documented[cid] = {key for key, topic in TOPICS.items() if re.search(topic.titles, excerpts)}
            documented_text[cid] = excerpts
        elif display:
            lines.append(_say(arabic, "Authorized local course excerpts", "مقتطفات المقرر ضمن العرض المحلي المصرح"))
            lines.extend(display)
        else:
            lines.append(_say(arabic, "Syllabus detail is unavailable for display in this answer.",
                              "لا تتوفر تفاصيل المنهج للعرض في هذه الإجابة."))
    if documented and len(documented) != len(ids):
        lines.extend(["", _say(arabic, "The displayed project material covers only some of the courses in this comparison.",
                               "تغطي مقتطفات المشروع المعروضة بعض المقررات في هذه المقارنة فقط.")])
    elif len(documented) >= 2:
        common = tuple(sorted(set.intersection(*documented.values())))
        if common:
            lines.extend(["", _say(arabic, "Areas mentioned in all displayed project excerpts",
                                   "مجالات مذكورة في مقتطفات المشروع لكل المقررات")
                          + ": " + _topic_labels(common, arabic) + "."])
        if relationship and len(ids) == 2:
            for foundational, applied in (ids, ids[::-1]):
                if (re.search(r"\bmatri(?:x|ces)\b|مصفوف", documented_text[foundational])
                        and re.search(r"\bvectoriz|الحساب المتجهي", documented_text[applied])):
                    lines.extend(["", _say(
                        arabic,
                        "Conceptual connection: working with vectors and matrices prepares you to understand "
                        "vectorized computation, where operations are applied across arrays.",
                        "الصلة المفاهيمية: يساعدك التعامل مع المتجهات والمصفوفات على فهم الحساب المتجهي، "
                        "حيث تُطبّق العمليات على المصفوفات بدلاً من معالجة كل عنصر على حدة.",
                    )])
                    break
    shared = sorted(set.intersection(*prerequisites.values()))
    if shared:
        lines += ["", _say(arabic, "Shared recorded prerequisites", "متطلبات سابقة مشتركة مسجلة")
                  + ": " + _labels(shared, courses, arabic) + "."]
    for later in ids:
        earlier = sorted(prerequisites[later].intersection(ids))
        if earlier:
            lines += ["", _say(arabic, "Verified registration link", "علاقة تسجيل موثقة") + ": "
                      + _labels(earlier, courses, arabic) + " → " + _labels([later], courses, arabic) + "."]
    if relationship or any(title_topics(courses[cid]) for cid in ids):
        lines += relationship_background(ids, courses, arabic)
    return Guidance("answer", "\n".join(lines), clear_topic=True)


def relationship_background(ids, courses, arabic: bool) -> list[str]:
    keys = tuple(dict.fromkeys(key for cid in ids for key in title_topics(courses[cid])))[:3]
    lines = ["", _say(arabic, "General educational context based on the course titles",
                      "سياق تعليمي عام يستند إلى أسماء المقررات")]
    if not keys:
        return lines + [_say(arabic, "I need a specific concept to explain the connection.",
                             "اذكر مفهوماً محدداً حتى أتمكن من توضيح العلاقة.")]
    lines.extend(_say(arabic, TOPICS[key].explanation_en, TOPICS[key].explanation_ar) for key in keys)
    lines.append(_say(arabic, "Use the reviewed Catalog for registration requirements.",
                      "ارجع إلى الفهرس المراجع لمعرفة متطلبات التسجيل."))
    return lines


def course_orientation(course: dict, arabic: bool) -> str:
    topics = title_topics(course)[:2]
    if not topics:
        return ""
    label = _say(arabic, "General study context from the reviewed Catalog title",
                 "سياق دراسي عام مستند إلى اسم المقرر في الفهرس المراجع")
    background = [_say(arabic, TOPICS[key].explanation_en, TOPICS[key].explanation_ar) for key in topics]
    return "\n".join([label + ":", *background])


def fit_compared_courses(ids, courses, rules, plan, arabic: bool) -> Guidance:
    checked = _checked_plan(plan, courses)
    if checked is None:
        return Guidance("clarification", _say(
            arabic,
            "Which goal matters most to you? Share your plan if you want me to check the compared courses against Core.",
            "ما الهدف الأهم إليك؟ شارك خطتك إذا أردت فحص المقررات المقارنة وفق القواعد المراجعة.",
        ))
    completed, _, facts = checked
    lines = [_say(arabic, "Planning check for the compared courses", "فحص تخطيطي للمقررات المقارنة")]
    lines.extend(_evaluate_plan(list(ids), completed, facts, courses, rules, arabic, False))
    lines.append(_say(arabic, "Tell me which skill you want to develop to narrow the choice.",
                      "اذكر المهارة التي ترغب في تطويرها لتضييق الخيارات."))
    return Guidance("answer", "\n".join(lines))


_CAREER_STAGE_ORDER = (
    "foundations", "programming", "mathematics", "machine_learning",
    "deep_learning", "specializations",
)
_CAREER_STAGE_LABELS = {
    "foundations": ("Foundations", "الأسس"),
    "programming": ("Programming", "البرمجة"),
    "mathematics": ("Mathematics", "الرياضيات"),
    "machine_learning": ("Machine learning", "التعلم الآلي"),
    "deep_learning": ("Deep learning", "التعلم العميق"),
    "specializations": ("Specializations", "التخصصات"),
}
_CAREER_RATIONALES = {
    "foundations": ("introduces AI problem-solving and algorithmic foundations.",
                    "يقدم أسس الذكاء الاصطناعي والخوارزميات وحل المشكلات."),
    "programming": ("builds a base for implementing and testing computing solutions.",
                    "يبني أساساً لتنفيذ الحلول الحاسوبية واختبارها."),
    "mathematics": ("supports representing data and reasoning about models.",
                    "يدعم تمثيل البيانات والاستدلال بشأن النماذج."),
    "machine_learning": ("introduces fitting and evaluating models with data.",
                         "يقدم بناء النماذج بالبيانات وتقييمها."),
    "deep_learning": ("extends model learning through multi-layer neural methods.",
                       "يوسع تعلم النماذج باستخدام أساليب الشبكات متعددة الطبقات."),
    "specializations": ("applies computing ideas to a focused area.",
                        "يطبق مفاهيم الحوسبة في مجال تخصصي محدد."),
}


def _career_stage(topic: str, course: dict) -> str:
    title = normalize_question(f"{course.get('name_en', '')} {course.get('name_ar', '')}")
    if topic in {"mathematics", "data", "decision_models"} or re.search(
        r"algebra|calculus|statistics|probabilit|mathematics|\u062c\u0628\u0631|\u062a\u0641\u0627\u0636\u0644|\u0627\u062d\u0635\u0627\u0621|\u0627\u062d\u062a\u0645\u0627\u0644", title,
    ):
        return "mathematics"
    if topic in {"artificial_intelligence", "algorithms", "systems"}:
        return "foundations"
    if topic == "programming":
        return "programming"
    if topic == "learning":
        if re.search(r"deep learning|neural networks?|التعلم العميق|الشبكات العصبية", title):
            return "deep_learning"
        return "machine_learning"
    return "specializations"


def _evidence_locator(excerpts: list[str]) -> str | None:
    for excerpt in excerpts:
        match = re.search(r"\[([^\[\]]+)\]\s*$", excerpt)
        if match:
            return match.group(1)
    return None


def _career_course_reason(stage: str, key: str, course: dict, arabic: bool) -> str:
    title = normalize_question(f"{course.get('name_en', '')} {course.get('name_ar', '')}")
    if stage == "foundations" and re.search(r"data structures|\u062a\u0631\u0627\u0643\u064a\u0628 \u0627\u0644\u0628\u064a\u0627\u0646\u0627\u062a", title):
        reason = ("organizes information for efficient computing.", "ينظم المعلومات لدعم المعالجة الحاسوبية بكفاءة.")
    elif stage == "foundations" and re.search(r"algorithm|\u062e\u0648\u0627\u0631\u0632\u0645", title):
        reason = ("builds ways to design and analyze computational solutions.", "يبني أساليب تصميم الحلول الحاسوبية وتحليلها.")
    elif stage == "programming" and re.search(r"object oriented|\boop\b|\u0643\u064a\u0646\u0648\u0646\u064a", title):
        reason = ("supports organizing larger programs into reusable components.", "يدعم تنظيم البرامج الأكبر في مكونات قابلة لإعادة الاستخدام.")
    elif stage == "mathematics" and re.search(r"probabilit|statistic|\u0627\u062d\u062a\u0645\u0627\u0644|\u0627\u062d\u0635\u0627\u0621", title):
        reason = ("supports reasoning about uncertainty and evaluating data.", "يدعم الاستدلال بشأن عدم اليقين وتقييم البيانات.")
    elif stage == "mathematics" and re.search(r"calculus|\u062a\u0641\u0627\u0636\u0644", title):
        reason = ("supports reasoning about changing quantities and optimization.", "يدعم فهم تغير الكميات والتحسين.")
    elif stage == "mathematics":
        reason = ("supports vector and matrix operations used to represent data.", "يدعم عمليات المتجهات والمصفوفات المستخدمة لتمثيل البيانات.")
    elif stage == "machine_learning" and re.search(r"application|\u062a\u0637\u0628\u064a\u0642", title):
        reason = ("connects machine-learning methods to applied problems.", "يربط أساليب التعلم الآلي بمشكلات تطبيقية.")
    elif stage == "specializations" and key == "vision":
        reason = ("extends the path to image analysis and visual information.", "يوسع المسار إلى تحليل الصور والمعلومات البصرية.")
    elif stage == "specializations" and key == "language":
        reason = ("extends the path to language and text-processing applications.", "يوسع المسار إلى تطبيقات اللغة ومعالجة النصوص.")
    else:
        reason = _CAREER_RATIONALES[stage]
    return _say(arabic, *reason)


def career_guidance(question, courses, rules, plan, arabic: bool, *, project_chunks=None) -> Guidance | None:
    path = study_path(question)
    if not path:
        return None
    checked = _checked_plan(plan, courses)
    candidates = {cid: title_topics(course) for cid, course in courses.items()}
    evidence = {}
    if project_chunks:
        patterns = {key: re.compile(TOPICS[key].titles) for key in path}
        for cid in courses:
            chunks = project_chunks(cid)
            for key, pattern in patterns.items():
                excerpts = []
                for probe_question, operation in (
                    ("Course topics", AcademicOperation.TOPICS),
                    ("Learning outcomes", AcademicOperation.OUTCOMES),
                    ("Course description", AcademicOperation.OVERVIEW),
                    ("Practical activities", AcademicOperation.OVERVIEW),
                ):
                    excerpts.extend(rg08_project_information.answer(
                        chunks, probe_question, operation, arabic, limit=1, excerpt_pattern=pattern,
                    ))
                if excerpts:
                    evidence[cid, key] = list(dict.fromkeys(excerpts))
    matched = {cid for cid, topics in candidates.items() if set(topics).intersection(path)}
    matched.update(cid for cid, _ in evidence)
    documented_only = bool(re.search(r"\bdocumented\b|موثق[ةه]?|مذكور[ةه]?", normalize_question(question)))
    if documented_only:
        matched = {cid for cid, _ in evidence}
    if checked is not None:
        completed, _, facts = checked
        academic_rules = load_academic_rules()
        matched = {
            cid for cid in matched if check_eligibility(
                completed, [cid], courses, rules, academic_context=facts,
                academic_rules=academic_rules,
            )[0]["status"] == "eligible"
        }
    if documented_only:
        introduction = _say(arabic, "Course suggestions supported by displayed project evidence.",
                            "اقتراحات مقررات تدعمها أدلة مصادر المشروع.")
    elif evidence:
        introduction = _say(arabic,
                            "Study suggestions from reviewed Catalog titles; project references appear where available.",
                            "اقتراحات دراسية من أسماء المقررات في الفهرس، مع مراجع المشروع عند توفرها.")
    else:
        introduction = _say(
            arabic,
            "Study path suggestions from reviewed Catalog titles; this is not an official course sequence.",
            "مسار تعلم مقترح من أسماء المقررات في الفهرس المراجع، وليس تسلسلاً جامعياً رسمياً.",
        )
    lines = [introduction, _say(arabic, "Check prerequisites and eligibility in the Planner.",
                                "تحقق من المتطلبات والأهلية في المخطط.")]
    if checked is not None:
        lines.append(_say(arabic, "Suggestions were screened with the plan you shared.",
                          "فُحصت الاقتراحات باستخدام الخطة التي شاركتها."))
    stages: dict[str, list[tuple[str, str]]] = {stage: [] for stage in _CAREER_STAGE_ORDER}
    used: set[str] = set()
    for key in path:
        candidates_for_key = sorted(
            (cid for cid in matched - used if (cid, key) in evidence or (not documented_only and key in candidates[cid])),
            key=lambda cid: (-len(evidence.get((cid, key), ())), cid),
        )
        if key == "learning":
            deep = [cid for cid in candidates_for_key if _career_stage(key, courses[cid]) == "deep_learning"][:2]
            machine = [cid for cid in candidates_for_key if _career_stage(key, courses[cid]) == "machine_learning"][:2]
            matches = machine + deep
        else:
            matches = candidates_for_key[:2]
        for cid in matches:
            used.add(cid)
            stage = _career_stage(key, courses[cid])
            stages[stage].append((cid, key))
    for stage in _CAREER_STAGE_ORDER:
        entries = stages[stage]
        if not entries:
            continue
        stage_label = _say(arabic, *_CAREER_STAGE_LABELS[stage])
        lines.extend(["", stage_label + ":"])
        for cid, key in entries[:3]:
            reason = _career_course_reason(stage, key, courses[cid], arabic)
            lines.append(f"- {_labels([cid], courses, arabic)} — {reason}")
            locator = _evidence_locator(evidence.get((cid, key), []))
            if locator:
                lines.append("  " + _say(arabic, "Evidence reference", "مرجع الدليل") + f": [{locator}]")
    if not used:
        lines.append(_say(arabic, "No matching suggestions passed the current check. Review your options in the Planner.",
                          "لم تجتز اقتراحات مطابقة الفحص الحالي. راجع خياراتك في المخطط."))
    return Guidance("answer", "\n".join(lines), clear_topic=True)
