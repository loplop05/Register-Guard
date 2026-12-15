"""Offline AM-60 experiment. The production KnowledgeAPI does not import this."""
from __future__ import annotations

import re
from types import SimpleNamespace

from . import rg08_retrieval_first_probe as baseline
from .rg08_evidence_validation import validate_evidence
from .rg08_retriever import tokenize

_COURSE_AR = r"(?:هذه المادة|هذه الماده|هالمادة|هالماده|هذا المقرر|(?:ال)?مادة|(?:ال)?ماده|(?:ال)?مقرر)"
_OVERVIEW_AR = re.compile(
    rf"(?:شو|ايش|ما|ما هي|ماهي|ماذا) (?:ال)?(?:مواضيع|موضوعات|محتوي) "
    rf"(?:{_COURSE_AR}|(?:المذكورة|المذكوره) في وصف (?:{_COURSE_AR}))"
)
_OVERVIEW_EN = re.compile(
    r"what (?:topics|subjects) (?:does (?:this course|the course|course) cover"
    r"|are (?:covered|taught) in (?:this course|the course|course))"
)
_GUIDANCE = (
    " For this general course overview, look for the subject matter explicitly stated "
    "in the course description and learning outcomes. Choose excerpts that together "
    "describe the main topics, preferring informative complementary spans over headings, "
    "assessment details, references or isolated examples. Return no IDs if the requested "
    "overview is not directly supported. Use the original question and the supplied spans."
)


def is_overview(question: str, course_id: str, language: str) -> bool:
    """Limit extra selection to short, standalone questions about course topics."""
    tokens = tokenize(question)
    if any(re.fullmatch(r"[0-9]{7}", token) and token != course_id for token in tokens):
        return False
    normalized = " ".join(token for token in tokens if token != course_id)
    rule = {"ar": _OVERVIEW_AR, "en": _OVERVIEW_EN}.get(language)
    return rule is not None and rule.fullmatch(normalized) is not None


class _SameHits:
    def __init__(self, course_id: str, ids: list[str]):
        self.course_id = course_id
        self.ids = ids

    def retrieve(self, course_id, question, *, top_k, method):
        if course_id != self.course_id or len(self.ids) > top_k or method != "hybrid":
            raise ValueError("Unexpected replay retrieval scope")
        return [SimpleNamespace(chunk_id=chunk_id, course_id=course_id) for chunk_id in self.ids]


def recover_overview(root, index, index_sha256, course_id, question, language, initial, *,
                     generate=baseline.call):
    """Try one additional selection and one unchanged review on the initial pool.

    Return the initial outcome if the attempt is invalid, rejected or unverified.
    The second result is an internal experiment even when all checks pass.
    """
    trace = {"attempted": False, "model_calls": 0, "outcome": "untouched"}
    if (initial["status"] != "relevance_review_rejected"
            or len(baseline.question_parts(question)) != 1
            or not is_overview(question, course_id, language)):
        return initial, trace

    trace["attempted"] = True
    stages = set()

    def bounded_generate(prompt, schema):
        fields = set(schema["required"])
        stage = "select" if fields == {"ids"} else "review"
        if stage in stages:
            raise TimeoutError("Experimental model-call budget exhausted")
        stages.add(stage)
        if stage == "select":
            instructions, marker, data = prompt.partition("\nDATA:\n")
            if not marker:
                raise ValueError("Unrecognized selection prompt")
            prompt = instructions + _GUIDANCE + marker + data
        trace["model_calls"] += 1
        return generate(prompt, schema)

    second = baseline.run(
        index, _SameHits(course_id, initial["retrieved_ids"]), course_id,
        question, language, generate=bounded_generate,
    )
    if second["status"] != "candidate_extractive_review_pending":
        trace["outcome"] = second["status"]
        return initial, trace

    for claim in second["claims"]:
        result = validate_evidence(root, index, course_id, {
            "chunk_id": claim["chunk_id"], "quote": claim["quote"],
            "active_pdf_page": claim["active_pdf_page"], "section_id": claim["section_id"],
            "source_file": claim["source_file"], "source_class": claim["source_class"],
            "active_pdf_sha256": claim["active_pdf_sha256"],
        }, index_sha256=index_sha256)
        if result["technical_integrity"] != "verified":
            trace["outcome"] = "technical_rejection"
            return initial, trace

    trace["outcome"] = "verified_internal_candidate"
    return second, trace
