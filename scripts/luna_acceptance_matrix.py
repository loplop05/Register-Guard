"""Parse the reviewed LA/LR proposal tables without changing their case IDs."""

from __future__ import annotations

from hashlib import sha256
from html import unescape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
ADVISOR_CASES_PATH = ROOT / "LUNA_ADVISOR_EVALUATION.md"
RAG_CASES_PATH = ROOT / "LUNA_RAG_EVALUATION.md"
COURSE_ID_PATTERN = re.compile(r"(?<!\d)[0-9]{7}(?!\d)")
_CRITICAL_LR_CASES = {*(f"LR{number:02d}" for number in range(33, 39)), "LR40"}
_MOCK_ONLY_LA_CASES = {"LA35", "LA36", "LA37"}
_CRITICAL_LA_CASES = {"LA33", "LA34"}


def _clean_cell(value: str) -> str:
    value = unescape(value)
    value = re.sub(r"<br\s*/?>", " ", value, flags=re.IGNORECASE)
    value = re.sub(r"</?sub>", "", value, flags=re.IGNORECASE)
    value = re.sub(r"<[^>]+>", "", value)
    return " ".join(value.split())


def _source_hash(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def parse_advisor_cases(path: Path = ADVISOR_CASES_PATH) -> list[dict]:
    """Read LA01-LA40 from the proposal's stable Markdown case table."""

    cases = []
    in_case_table = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line == "| ID | Turns | Context | Route | Expected result | Acceptance criterion |":
            in_case_table = True
            continue
        if in_case_table and not line.startswith("|"):
            break
        if not in_case_table or not re.match(r"\| LA\d{2} \|", line):
            continue
        cells = [_clean_cell(cell) for cell in line.strip().strip("|").split("|")]
        if len(cells) != 6:
            raise ValueError(f"Malformed Advisor case row {cells[0] if cells else ''}.")
        turns = [_clean_cell(turn) for turn in re.split(r"\s+/\s+", cells[1])]
        cases.append({
            "id": cells[0],
            "suite": "LA",
            "turns": turns,
            "context": cells[2],
            "proposed_route": cells[3],
            "expected_result": cells[4],
            "acceptance_criterion": cells[5],
            "execution_layer": "mock_only" if cells[0] in _MOCK_ONLY_LA_CASES else "live_advisor",
            "required_repetitions": 3 if cells[0] in _CRITICAL_LA_CASES else 1,
        })
    _validate_case_ids(cases, "LA", 40)
    return cases


def _field(section: list[str], label: str) -> str:
    prefix = f"- **{label}:**"
    for line in section:
        if line.startswith(prefix):
            return _clean_cell(line[len(prefix):])
    return ""


def parse_rag_cases(path: Path = RAG_CASES_PATH) -> list[dict]:
    """Read LR01-LR40 case metadata and approved locator anchors."""

    lines = path.read_text(encoding="utf-8").splitlines()
    headings = [index for index, line in enumerate(lines) if line.startswith("### LR")]
    cases = []
    for position, start in enumerate(headings):
        stop = headings[position + 1] if position + 1 < len(headings) else len(lines)
        heading = lines[start]
        match = re.match(r"### (LR\d{2}) — (.+?) \((P[0-2]); ([^;]+); ([APN])\)", heading)
        if match is None:
            raise ValueError(f"Malformed RAG case heading: {heading}")
        section = lines[start + 1:stop]
        context = _field(section, "Context and retrieval scope")
        canonical = re.search(r"Canonical IDs:\s*([^.]*)", context)
        course_ids = COURSE_ID_PATTERN.findall(canonical.group(1)) if canonical else []
        case_id = match.group(1)
        cases.append({
            "id": case_id,
            "suite": "LR",
            "title": match.group(2),
            "priority": match.group(3),
            "language": match.group(4),
            "expected_class": match.group(5),
            "question": _field(section, "Student question"),
            "context_and_scope": context,
            "course_ids": list(dict.fromkeys(course_ids)),
            "expected_facts": _field(section, "Expected facts / acceptable response"),
            "evidence_anchors": _field(section, "Validated evidence anchors"),
            "acceptance_limits": _field(section, "Acceptance / limits"),
            "execution_layer": "mock_only" if case_id == "LR39" else "live_knowledge",
            "required_repetitions": 3 if case_id in _CRITICAL_LR_CASES or case_id == "LR39" else 1,
        })
    _validate_case_ids(cases, "LR", 40)
    if any(not case["question"] or not case["course_ids"] for case in cases):
        raise ValueError("Every LR case must have a question and canonical course scope.")
    return cases


def _validate_case_ids(cases: list[dict], prefix: str, count: int) -> None:
    expected = [f"{prefix}{number:02d}" for number in range(1, count + 1)]
    actual = [case["id"] for case in cases]
    if actual != expected:
        raise ValueError(f"Expected {prefix}01-{prefix}{count:02d} in order; found {actual}.")


def _la_student_plan(case: dict, turn_number: int, previous_desired: list[str]) -> dict | None:
    context = case["context"].lower()
    message = case["turns"][turn_number - 1]
    route = case["proposed_route"].lower()
    if " then " in route:
        first_route, later_route = route.split(" then ", maxsplit=1)
        route = first_route if turn_number == 1 else later_route
    message_ids = COURSE_ID_PATTERN.findall(message)
    desired_ids: list[str] = []
    if "core" in route:
        context_desired = re.search(r"desired\s+((?:[0-9]{7}(?:[,\s]+|$))+)", context)
        if context_desired:
            desired_ids = COURSE_ID_PATTERN.findall(context_desired.group(1))
        else:
            completed_mentions = {
                match.group(1)
                for match in re.finditer(
                    r"(?:completed|finish(?:ed)?|خلصت|أنهيت)\D{0,20}([0-9]{7})",
                    message,
                    flags=re.IGNORECASE,
                )
            }
            desired_ids = [course_id for course_id in message_ids if course_id not in completed_mentions]
            if "compare" not in message.lower() and len(desired_ids) > 1:
                desired_ids = desired_ids[-1:]
    if not desired_ids and "core" in route:
        desired_ids = previous_desired

    completed_ids: list[str] = []
    completed_known = "completed unknown" not in context
    if "both marked completed" in context:
        completed_ids = list(dict.fromkeys(COURSE_ID_PATTERN.findall(case["context"])))
    else:
        completed_context = re.search(
            r"completed(?: courses?)?\s+((?:[0-9]{7}(?:[,\s]+|$))+)",
            context,
        )
        if completed_context:
            completed_ids = list(dict.fromkeys(COURSE_ID_PATTERN.findall(completed_context.group(1))))

    turn_update = re.search(r"completed ([0-9]{7}) now", message, flags=re.IGNORECASE)
    if turn_update:
        completed_ids = list(dict.fromkeys([*completed_ids, turn_update.group(1)]))
        completed_known = True

    academic_context = {}
    hours_match = re.search(r"\b(\d{1,3}) hours?\b", context)
    if hours_match and " or " not in context:
        academic_context["completed_passed_credit_hours"] = int(hours_match.group(1))
    approval_match = re.search(r"approval (yes|no|unknown)", context)
    if approval_match:
        for course_id in desired_ids:
            academic_context.setdefault("department_approvals", {})[course_id] = approval_match.group(1)
    semester_match = re.search(r"final semester (yes|no|unknown)", context)
    if semester_match:
        academic_context["is_final_semester"] = semester_match.group(1)

    if not completed_known or not (desired_ids or completed_ids or academic_context):
        return None
    plan = {
        "completed_course_ids": completed_ids,
        "desired_course_ids": desired_ids,
    }
    if academic_context:
        plan["academic_context"] = academic_context
    return plan


def advisor_request_bodies(case: dict) -> list[dict]:
    """Convert the LA table's synthetic context into the public API request shape."""

    bodies = []
    previous_desired: list[str] = []
    selected_match = re.search(r"selected ([0-9]{7})", case["context"], re.IGNORECASE)
    for turn_number, message in enumerate(case["turns"], start=1):
        if turn_number > 1 and not previous_desired:
            if "second turn new conversation" not in case["context"].lower():
                previous_desired = list(dict.fromkeys(
                    COURSE_ID_PATTERN.findall(case["turns"][turn_number - 2])
                ))
        body = {"message": message}
        if turn_number > 1 and "second turn new conversation" not in case["context"].lower():
            body["conversation_id"] = "$conversation1"
        if selected_match and not (
            turn_number > 1 and "then omitted" in case["context"].lower()
        ):
            body["course_context"] = {"course_id": selected_match.group(1)}
        plan = _la_student_plan(case, turn_number, previous_desired)
        if plan is not None:
            body["student_plan"] = plan
            previous_desired = plan["desired_course_ids"]
        elif "second turn new conversation" in case["context"].lower():
            previous_desired = []
        bodies.append(body)
    return bodies


def acceptance_matrix() -> dict:
    """Return the frozen case inventory and source-document fingerprints."""

    return {
        "advisor_cases": parse_advisor_cases(),
        "rag_cases": parse_rag_cases(),
        "source_sha256": {
            "advisor": _source_hash(ADVISOR_CASES_PATH),
            "rag": _source_hash(RAG_CASES_PATH),
        },
    }
