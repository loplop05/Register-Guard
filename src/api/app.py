"""Local HTTP API that reads the reviewed catalog and delegates decisions to Core."""

from collections import defaultdict
import asyncio
import json
from contextlib import asynccontextmanager
from functools import partial
import os
import re
from threading import Event, Thread
from typing import get_args
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import StreamingResponse
from starlette.concurrency import run_in_threadpool

from src.api.schemas import (
    AdvisorMessageRequest,
    AdvisorMessageResponse,
    AdvisorResetRequest,
    AlternativeRecord,
    CatalogResponse,
    CourseCheckRecord,
    CourseRecord,
    EligibilityRequest,
    EligibilityResponse,
)
from src.api import advisor_access, advisor_runtime
from src.advisor_stream import TurnStream, check_cancelled, stream_scope
from src.api.advisor_guidance import InvalidStudentPlan, _checked_plan
from src.contracts import EnglishNameClassification
from src.core.academic_rules import AcademicRulesValidationError, load_academic_rules
from src.core.alternatives import find_alternatives
from src.core.catalog import CatalogValidationError, load_catalog
from src.core.checker import check_eligibility
from src.knowledge.rg08_web_release import local_pilot_scopes

COURSE_ID = re.compile(r"^[0-9]{7}$")
_VALID_ENGLISH_NAME_CLASSIFICATIONS = frozenset(get_args(EnglishNameClassification))
ADVISORY_NOTICE = (
    "Advisory only. This project-reviewed pilot catalog is not official "
    "registration policy and does not check seats or timetable fit."
)

@asynccontextmanager
async def lifespan(_app: FastAPI):
    if os.getenv("RG08_PREWARM") == "1":
        Thread(target=advisor_runtime.prewarm_knowledge, name="rg08-prewarm", daemon=True).start()
    yield


app = FastAPI(
    title="RegisterGuard Local API",
    version="1.0.0",
    docs_url=None,
    redoc_url=None,
    lifespan=lifespan,
)


def _local_academic_pilot(request: Request, actor: str | None) -> bool:
    if not actor or not actor.startswith("local:"):
        return False
    if any(name == "forwarded" or name.startswith("x-forwarded-") for name in request.headers):
        return False
    return True


@app.get("/api/v1/advisor/readiness")
def advisor_readiness(request: Request, response: Response) -> dict[str, str | list[str]]:
    runtime = advisor_runtime.runtime_readiness()
    response.headers["Cache-Control"] = "no-store"
    messaging, actor = advisor_access.access(request, response)
    pilot = {}
    if (runtime.get("knowledge") == "verified" and advisor_runtime.academic_display_enabled()
            and _local_academic_pilot(request, actor)):
        courses = sorted(local_pilot_scopes(advisor_runtime.ROOT))
        if courses:
            pilot["academic_pilot_courses"] = courses
        if len(courses) == 1:
            pilot["academic_pilot"] = courses[0]
    if runtime["status"] != "configured":
        messaging = "unavailable" if runtime.get("catalog") == "unavailable" else "missing_configuration"
    return {**runtime, **pilot, "messaging": messaging, "streaming": "ndjson" if messaging == "available" else "disabled"}


@app.post(
    "/api/v1/advisor/message",
    response_model=AdvisorMessageResponse,
    response_model_exclude_none=True,
)
async def advisor_message(http: Request, response: Response) -> AdvisorMessageResponse:
    actor, request, work, order, acknowledged = await _prepare_message(http)
    response.headers["Cache-Control"] = "no-store"
    revision = uuid4().hex
    result = await _run_message(actor, request, work, order, acknowledged, revision)
    response.headers["X-RG-Advisor-Revision"] = revision
    return result


async def _prepare_message(http: Request):
    actor = advisor_access.require_access(http)
    order = advisor_runtime.conversations.issue_order()
    request = await advisor_access.read_json(http, AdvisorMessageRequest)
    acknowledged = http.headers.get("X-RG-Advisor-Revision")
    if acknowledged is not None and (
        not request.conversation_id or not re.fullmatch(r"[0-9a-f]{32}", acknowledged)
    ):
        raise HTTPException(422, "Invalid conversation revision.")
    message = request.message.strip()
    if not message:
        raise HTTPException(status_code=422, detail="Enter a question.")
    if (await run_in_threadpool(advisor_runtime.runtime_readiness))["status"] != "configured":
        raise HTTPException(status_code=503, detail="The advisor is unavailable.")
    if await http.is_disconnected():
        raise HTTPException(499, detail="The request was disconnected.")
    selected_course_id = request.course_context.course_id if request.course_context else None
    work = partial(
        advisor_runtime.ask_with_presentation,
        message,
        request.conversation_id,
        selected_course_id=selected_course_id,
        owner=actor,
        student_plan=request.student_plan,
        presentation_mode="local_pilot" if _local_academic_pilot(http, actor) else "released",
    )
    return actor, request, work, order, acknowledged


async def _run_message(actor, request, work, order, acknowledged, revision, stream=None):
    def admit():
        turn = partial(work, revision=revision)
        if request.student_plan is not None:
            _checked_plan(request.student_plan, load_catalog()[0])
        if request.conversation_id:
            ticket = advisor_runtime.conversations.admit(
                request.conversation_id, actor, acknowledged,
                order=order,
            )
            turn = partial(turn, admission=ticket)
        if stream is None:
            return turn

        def produce():
            with stream_scope(stream):
                check_cancelled()
                return turn()

        return produce

    try:
        conversation_id, reply = await advisor_access.run_message(actor, work, admit=admit)
    except advisor_runtime.SupersededTurn as exc:
        raise HTTPException(409, "A newer turn superseded this request.") from exc
    except HTTPException:
        raise
    except InvalidStudentPlan as exc:
        raise HTTPException(status_code=422, detail="The shared plan contains an unknown course.") from exc
    except KeyError as exc:
        raise HTTPException(status_code=410, detail=str(exc)) from exc
    except OverflowError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="The advisor could not respond safely.") from exc
    return AdvisorMessageResponse(
        conversation_id=conversation_id, kind=reply.kind, text=reply.text,
        academic=reply.presentation.academic if reply.presentation else None,
        approved_sources=reply.presentation.approved_sources if reply.presentation else None,
    )


@app.post("/api/v1/advisor/message/stream")
async def advisor_message_stream(http: Request):
    actor, request, work, order, acknowledged = await _prepare_message(http)
    loop = asyncio.get_running_loop()
    events = asyncio.Queue()
    cancelled = Event()

    def emit(kind, value):
        if not cancelled.is_set():
            loop.call_soon_threadsafe(events.put_nowait, {"event": kind, "value": value})

    stream = TurnStream(emit, cancelled, acknowledged=acknowledged)

    sequence = 0

    def frame(event):
        nonlocal sequence
        sequence += 1
        return json.dumps({**event, "sequence": sequence}, ensure_ascii=False, separators=(",", ":")) + "\n"

    async def generate():
        task = asyncio.create_task(_run_message(actor, request, work, order, acknowledged, stream.revision, stream))
        receive = None
        delivered = False
        try:
            yield frame({"event": "progress", "value": "checking"})
            while not task.done():
                receive = asyncio.create_task(events.get())
                await asyncio.wait((task, receive), return_when=asyncio.FIRST_COMPLETED)
                if receive.done():
                    yield frame(receive.result())
                else:
                    receive.cancel()
            while not events.empty():
                yield frame(events.get_nowait())
            result = task.result()
            yield frame({"event": "done", "value": result.model_dump(mode="json", exclude_none=True)})
            delivered = True
        except HTTPException as error:
            yield frame({"event": "error", "value": error.status_code})
        finally:
            if receive:
                receive.cancel()
            if not delivered:
                stream.cancel()
                task.cancel()

    return StreamingResponse(generate(), media_type="application/x-ndjson", headers={
        "Cache-Control": "no-store", "X-Accel-Buffering": "no",
        "X-RG-Advisor-Revision": stream.revision,
    })


@app.post("/api/v1/advisor/reset", status_code=204)
async def advisor_reset(http: Request) -> None:
    actor = advisor_access.require_access(http)
    order = advisor_runtime.conversations.issue_order()
    request = await advisor_access.read_json(http, AdvisorResetRequest)
    if await http.is_disconnected():
        raise HTTPException(499, detail="The request was disconnected.")
    try:
        advisor_runtime.conversations.reset(
            request.conversation_id, actor, http.headers.get("X-RG-Advisor-Revision"), order=order,
        )
    except advisor_runtime.SupersededTurn as exc:
        raise HTTPException(409, "A newer turn superseded this reset.") from exc


@app.get("/api/v1/health")
def health() -> dict[str, str]:
    try:
        load_catalog()
    except CatalogValidationError as exc:
        raise HTTPException(status_code=503, detail="The pilot catalog is unavailable.") from exc
    return {"status": "ok", "catalog": "available"}


@app.get("/api/v1/catalog", response_model=CatalogResponse)
def get_catalog() -> CatalogResponse:
    try:
        courses, prerequisites = load_catalog()
    except CatalogValidationError as exc:
        raise HTTPException(status_code=503, detail="The pilot catalog is unavailable.") from exc

    prerequisite_ids: dict[str, list[str]] = defaultdict(list)
    for edge in prerequisites:
        prerequisite_ids[edge["course_id"]].append(edge["required_course_id"])

    records = []
    for course_id, course in sorted(courses.items()):
        name_en = course.get("name_en")
        classification = course.get("name_en_classification")
        if (
            isinstance(name_en, str)
            and name_en.strip()
            and isinstance(classification, str)
            and classification.strip() in _VALID_ENGLISH_NAME_CLASSIFICATIONS
        ):
            name_en = name_en.strip()
            classification = classification.strip()
        else:
            # Keep labels and their provenance paired at the HTTP boundary.
            name_en = None
            classification = None

        records.append(
            CourseRecord(
                course_id=course_id,
                name_ar=course["name_ar"],
                name_en=name_en,
                name_en_classification=classification,
                credits=course["credits"],
                category=course["category"],
                review_status=course["review_status"],
                prerequisite_review_status=course["prerequisite_review_status"],
                prerequisite_coverage_complete=bool(
                    course.get("prerequisite_coverage_complete", False)
                ),
                prerequisite_ids=sorted(prerequisite_ids[course_id]),
            )
        )
    return CatalogResponse(
        courses=records,
        catalog_count=len(records),
        advisory_notice=ADVISORY_NOTICE,
    )


@app.post("/api/v1/eligibility/check", response_model=EligibilityResponse)
def check_courses(request: EligibilityRequest) -> EligibilityResponse:
    submitted_ids = [*request.completed_course_ids, *request.desired_course_ids]
    if any(not COURSE_ID.fullmatch(course_id) for course_id in submitted_ids):
        raise HTTPException(
            status_code=422,
            detail="Course IDs must be seven ASCII digits; keep leading zeroes.",
        )
    if request.academic_context and any(
        not COURSE_ID.fullmatch(course_id)
        for course_id in request.academic_context.exempted_course_ids
    ):
        raise HTTPException(status_code=422, detail="Exempted course IDs must be seven digits.")

    payload = request.model_dump(exclude_none=True)
    if "academic_context" in payload:
        payload["academic_context"] = request.academic_context.model_dump(exclude_none=True, exclude_unset=True)

    try:
        courses, prerequisites = load_catalog()
        rules = load_academic_rules()
        checks = check_eligibility(
            payload["completed_course_ids"],
            payload["desired_course_ids"],
            courses,
            prerequisites,
            academic_context=payload.get("academic_context"),
            academic_rules=rules,
        )
        alternatives = find_alternatives(
            payload["completed_course_ids"],
            payload["desired_course_ids"],
            courses,
            prerequisites,
            academic_context=payload.get("academic_context"),
            academic_rules=rules,
        )
    except (CatalogValidationError, AcademicRulesValidationError) as exc:
        raise HTTPException(
            status_code=503,
            detail="The reviewed course rules are unavailable. No result was calculated.",
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="The deterministic Core could not produce a result. No result was calculated.",
        ) from exc
    if not checks:
        raise HTTPException(status_code=503, detail="No result was calculated.")

    checks = [
        CourseCheckRecord(
            course_id=check["course_id"],
            status=check["status"],
            reason=check["reason"],
            missing_prerequisites=check["missing_prerequisites"],
            unmet_conditions=[
                {"code": issue["code"], "status": issue["status"], "reason": issue["reason"]}
                for issue in check.get("unmet_conditions", [])
            ],
        )
        for check in checks
    ]
    alternatives = [
        AlternativeRecord(course_id=item["course_id"], reason=item["reason"])
        for item in alternatives
    ]
    return EligibilityResponse(
        checks=checks,
        alternatives=alternatives,
        advisory_notice=ADVISORY_NOTICE,
    )
