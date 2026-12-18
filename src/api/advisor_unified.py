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

_COMPARE = re.compile(r"\bcompare\b|\bdifferences?\b|\bversus\b|\bin common\b|\bsimilarities\b|قارن|الفرق|اوجه الشبه")
_RELATION = re.compile(
    r"\b(?:relationship|complement)\b|\bhow (?:does|can|is|are)\b.{0,160}\b(?:support|help|prepare|relate|related|connected)\b"
    r"|\bexplain how\b.{0,130}\b(?:support|helps?|prepares?|relates?)\b"
    r"|علاق(?:ة|تها)|كيف.{0,100}(?:بتساعد|بتفيد|بساعد|بفيد)|(?:ليش|لماذا).{0,60}مهم"
)
_COMPARISON_PRONOUN = re.compile(r"\b(?:it|that course)\b|بينها وبين|بينه وبين")
_PAIR_FIT = re.compile(
    r"\bwhich (?:one|of (?:these|those))\b.{0,70}\b(?:fit|choose|take|better|suit)"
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
    lines = [_say(
        arabic, "Study suggestions from reviewed Catalog titles. Use the Planner to confirm registration conditions.",
        "اقتراحات دراسية من أسماء المقررات في الفهرس المراجع. راجع المخطط للتحقق من شروط التسجيل.",
    )]
    if evidence:
        lines[0] = _say(arabic, "Documented topics from the project Knowledge Base take priority. Other suggestions use Catalog titles.",
                        "تُعطى الأولوية للموضوعات الموثقة في قاعدة معرفة المشروع. الخيارات الأخرى مبنية على أسماء الفهرس.")
    if documented_only:
        lines[0] = _say(arabic, "Course suggestions supported by displayed project excerpts.",
                        "اقتراحات مقررات تدعمها مقتطفات المشروع المعروضة.")
    if checked is not None:
        lines.append(_say(arabic, "Each suggestion was screened individually with the shared plan.",
                          "فُحص كل اقتراح على حدة باستخدام الخطة التي شاركتها."))
    used = set()
    for key in path:
        matches = sorted(
            (cid for cid in matched - used if (cid, key) in evidence or (not documented_only and key in candidates[cid])),
            key=lambda cid: (-len(evidence.get((cid, key), ())), cid),
        )[:2]
        if matches:
            used.update(matches)
            lines.extend(["", _topic_labels((key,), arabic) + ": " + _labels(matches, courses, arabic) + ".",
                          _say(arabic, TOPICS[key].explanation_en, TOPICS[key].explanation_ar)])
            for cid in matches:
                lines.extend(evidence.get((cid, key), [])[:1])
    if not used:
        lines.append(_say(arabic, "No matching suggestions passed the current check. Review your options in the Planner.",
                          "لم تجتز اقتراحات مطابقة الفحص الحالي. راجع خياراتك في المخطط."))
    return Guidance("answer", "\n".join(lines), clear_topic=True)
