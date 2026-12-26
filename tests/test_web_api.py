"""HTTP boundary tests against the project catalog and deterministic Core."""

import csv
from collections import Counter
from pathlib import Path

from fastapi.testclient import TestClient
from pydantic import ValidationError
import pytest

from src.api.app import app
from src.api import advisor_access, advisor_runtime
from src.api.schemas import ApprovedSourcesBundle
from src.core.academic_rules import load_academic_rules
from src.core.alternatives import find_alternatives
from src.core.catalog import _load_english_names, load_catalog
from src.core.checker import check_eligibility

client = TestClient(app)

_ADVISOR_ORIGIN = "https://advisor.example"
_PROXY_SECRET = "t" * 32


@pytest.fixture
def advisor_client(monkeypatch):
    monkeypatch.setenv("RG_ADVISOR_MESSAGING", "proxy")
    monkeypatch.setenv("RG_ADVISOR_ORIGIN", _ADVISOR_ORIGIN)
    monkeypatch.setenv("RG_ADVISOR_PROXY_SECRET", _PROXY_SECRET)
    monkeypatch.setattr(advisor_access, "_total", 0)
    monkeypatch.setattr(advisor_access, "_per_actor", advisor_access.defaultdict(int))
    return TestClient(app, base_url=_ADVISOR_ORIGIN, headers={
        "origin": _ADVISOR_ORIGIN,
        "x-rg-proxy-secret": _PROXY_SECRET,
        "x-rg-advisor-subject": "synthetic-student",
    })


def test_catalog_endpoint_serves_real_project_catalog_without_internal_sources():
    response = client.get("/api/v1/catalog")

    assert response.status_code == 200
    payload = response.json()
    assert payload["catalog_count"] == 61
    assert payload["data_source"] == "project_reviewed_pilot"
    assert any(course["course_id"] == "0420101" for course in payload["courses"])
    assert all("name_en" in course for course in payload["courses"])
    assert all(course["name_en"] is None or isinstance(course["name_en"], str) for course in payload["courses"])
    assert all("name_en_classification" in course for course in payload["courses"])
    assert all(
        (course["name_en"] is None) == (course["name_en_classification"] is None)
        for course in payload["courses"]
    )
    assert "source_ref" not in response.text


def test_catalog_endpoint_preserves_real_english_labels_and_provenance_by_course_id():
    root = Path(__file__).resolve().parents[1]
    with (root / "data/plan/courses.csv").open(encoding="utf-8-sig", newline="") as handle:
        catalog_rows = {row["course_id"]: row for row in csv.DictReader(handle)}
    with (root / "data/plan/course_names_en.csv").open(
        encoding="utf-8-sig", newline=""
    ) as handle:
        name_rows = {row["course_id"]: row for row in csv.DictReader(handle)}

    response = client.get("/api/v1/catalog")

    assert response.status_code == 200
    api_courses = {course["course_id"]: course for course in response.json()["courses"]}
    assert len(api_courses) == 61
    assert set(api_courses) == set(catalog_rows) == set(name_rows)
    assert Counter(row["name_en_classification"] for row in name_rows.values()) == {
        "source_english_title_unverified": 5,
        "project_translation": 21,
        "project_descriptor": 6,
        "project_reviewed_label": 29,
    }
    for course_id, row in catalog_rows.items():
        api_course = api_courses[course_id]
        name = name_rows[course_id]
        assert api_course["name_ar"] == row["name_ar"]
        assert api_course["name_en"] == name["name_en"].strip()
        assert api_course["name_en_classification"] == name["name_en_classification"]
    assert api_courses["0420101"]["course_id"] == "0420101"
    assert api_courses["0142436"]["name_en"] == "Machine Learning Applications"
    assert api_courses["0142490"]["name_en"] == "Field Training"


def test_catalog_endpoint_returns_a_reviewed_english_name_when_available(monkeypatch):
    course = {
        "name_ar": "مقرر تجريبي",
        "name_en": "Synthetic course name",
        "name_en_classification": "project_reviewed_label",
        "credits": 3,
        "category": "university_required",
        "review_status": "verified",
        "prerequisite_review_status": "verified",
        "prerequisite_coverage_complete": True,
    }
    monkeypatch.setattr("src.api.app.load_catalog", lambda: ({"0420101": course}, []))

    response = client.get("/api/v1/catalog")

    assert response.status_code == 200
    course = response.json()["courses"][0]
    assert course["name_en"] == "Synthetic course name"
    assert course["name_en_classification"] == "project_reviewed_label"


def test_catalog_endpoint_hides_english_name_without_valid_classification(monkeypatch):
    course = {
        "name_ar": "مقرر تجريبي",
        "name_en": "Unpaired label",
        "name_en_classification": "unreviewed_guess",
        "credits": 3,
        "category": "university_required",
        "review_status": "verified",
        "prerequisite_review_status": "verified",
        "prerequisite_coverage_complete": True,
    }
    monkeypatch.setattr("src.api.app.load_catalog", lambda: ({"0420101": course}, []))

    response = client.get("/api/v1/catalog")

    assert response.status_code == 200
    projected = response.json()["courses"][0]
    assert projected["name_en"] is None
    assert projected["name_en_classification"] is None


def test_complete_english_name_sidecar_pairs_all_61_names_and_classifications(
    tmp_path, monkeypatch
):
    catalog, prerequisites = load_catalog()
    classifications = (
        "source_english_title_unverified",
        "project_translation",
        "project_descriptor",
        "project_reviewed_label",
    )
    sidecar = tmp_path / "course_names_en.csv"
    rows = ["course_id,name_en,name_en_classification"]
    expected = {}
    for index, course_id in enumerate(sorted(catalog)):
        name_en = f"Synthetic English title {index}"
        classification = classifications[index % len(classifications)]
        rows.append(f"{course_id},{name_en},{classification}")
        expected[course_id] = (name_en, classification)
    sidecar.write_text("\n".join(rows) + "\n", encoding="utf-8")
    monkeypatch.setattr("src.core.catalog._ENGLISH_NAMES_PATH", sidecar)

    loaded_catalog, loaded_prerequisites = load_catalog()

    assert len(loaded_catalog) == 61
    assert {
        course_id: (course["name_en"], course["name_en_classification"])
        for course_id, course in loaded_catalog.items()
    } == expected
    assert {course["name_en_classification"] for course in loaded_catalog.values()} == set(
        classifications
    )
    assert "0101101" in loaded_catalog  # Leading zeroes remain part of the ID.
    assert check_eligibility([], ["0420101"], catalog, prerequisites) == check_eligibility(
        [], ["0420101"], loaded_catalog, loaded_prerequisites
    )


def test_invalid_english_name_sidecar_falls_back_without_partial_names(
    tmp_path, monkeypatch
):
    catalog, _ = load_catalog()
    sidecar = tmp_path / "course_names_en.csv"
    rows = ["course_id,name_en,name_en_classification"]
    for course_id in sorted(catalog):
        classification = (
            "invalid_classification" if course_id == "0101101" else "project_translation"
        )
        rows.append(f"{course_id},Synthetic title,{classification}")
    sidecar.write_text("\n".join(rows) + "\n", encoding="utf-8")
    monkeypatch.setattr("src.core.catalog._ENGLISH_NAMES_PATH", sidecar)

    loaded_catalog, _ = load_catalog()

    assert _load_english_names(sidecar, set(catalog)) == {}
    assert all("name_en" not in course for course in loaded_catalog.values())
    assert all("name_en_classification" not in course for course in loaded_catalog.values())


def test_incomplete_english_name_sidecar_does_not_block_the_catalog(
    tmp_path, monkeypatch
):
    catalog, _ = load_catalog()
    sidecar = tmp_path / "course_names_en.csv"
    sidecar.write_text(
        "course_id,name_en,name_en_classification\n"
        "0420101,Incomplete mapping,project_reviewed_label\n",
        encoding="utf-8",
    )
    monkeypatch.setattr("src.core.catalog._ENGLISH_NAMES_PATH", sidecar)

    loaded_catalog, _ = load_catalog()

    assert len(loaded_catalog) == len(catalog) == 61
    assert all("name_en" not in course for course in loaded_catalog.values())
    assert all("name_en_classification" not in course for course in loaded_catalog.values())


def test_missing_english_name_sidecar_keeps_the_arabic_catalog_available(
    tmp_path, monkeypatch
):
    missing_sidecar = tmp_path / "missing_course_names_en.csv"
    monkeypatch.setattr("src.core.catalog._ENGLISH_NAMES_PATH", missing_sidecar)

    catalog, prerequisites = load_catalog()

    assert len(catalog) == 61
    assert prerequisites
    assert all("name_en" not in course for course in catalog.values())
    assert all("name_en_classification" not in course for course in catalog.values())


def test_eligibility_endpoint_returns_exact_core_status_for_a_user_request():
    request = {
        "completed_course_ids": [],
        "desired_course_ids": ["0420101"],
        "message": "Check this course",
        "academic_context": {"completed_passed_credit_hours": 0},
    }
    response = client.post("/api/v1/eligibility/check", json=request)

    assert response.status_code == 200
    payload = response.json()
    courses, prerequisites = load_catalog()
    expected = check_eligibility(
        request["completed_course_ids"],
        request["desired_course_ids"],
        courses,
        prerequisites,
        academic_context=request["academic_context"],
        academic_rules=load_academic_rules(),
    )
    expected_alternatives = find_alternatives(
        request["completed_course_ids"],
        request["desired_course_ids"],
        courses,
        prerequisites,
        academic_context=request["academic_context"],
        academic_rules=load_academic_rules(),
    )
    assert payload["checks"][0]["status"] == expected[0]["status"]
    assert [item["course_id"] for item in payload["alternatives"]] == [
        item["course_id"] for item in expected_alternatives
    ]
    assert payload["checks"][0]["course_id"] == "0420101"
    assert payload["data_source"] == "project_reviewed_pilot"
    assert "retrieved_evidence" not in response.text
    assert "source_refs" not in response.text


def test_eligibility_endpoint_accepts_frontend_selection_field_names():
    response = client.post(
        "/api/v1/eligibility/check",
        json={"completed": [], "desired": ["0420101"], "message": "Check this course"},
    )

    assert response.status_code == 200
    assert response.json()["checks"][0]["course_id"] == "0420101"


def test_eligibility_endpoint_rejects_malformed_ids_and_unknown_fields():
    malformed = client.post(
        "/api/v1/eligibility/check",
        json={"completed_course_ids": [], "desired_course_ids": ["420101"]},
    )
    unknown_field = client.post(
        "/api/v1/eligibility/check",
        json={
            "completed_course_ids": [],
            "desired_course_ids": ["0420101"],
            "retrieved_evidence": [{"text": "private"}],
        },
    )

    assert malformed.status_code == 422
    assert unknown_field.status_code == 422


def test_eligibility_endpoint_rejects_non_ascii_course_digits():
    response = client.post(
        "/api/v1/eligibility/check",
        json={"completed_course_ids": [], "desired_course_ids": ["٠٤٢٠١٠١"]},
    )

    assert response.status_code == 422


def test_health_endpoint_requires_a_loadable_catalog():
    assert load_catalog()[0]
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "catalog": "available"}


@pytest.mark.parametrize("scenario", ["disconnect", "superseded", "newer_cancelled", "readiness", "legacy_readiness",
    "held_legacy_stream", "held_json_stream", "held_stream_json", "held_json_json", "held_stream_stream",
])
def test_cancelled_older_http_stream_preserves_newer_turn(monkeypatch, advisor_client, scenario):
    """Hold the first worker before registration and disconnect its real HTTP socket."""
    import importlib
    import json
    import socket
    from contextlib import contextmanager
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event, Thread

    import httpx
    import uvicorn

    api = importlib.import_module("src.api.app")
    store = advisor_runtime.ConversationStore()
    monkeypatch.setattr(advisor_runtime, "conversations", store)
    monkeypatch.setattr(advisor_runtime, "runtime_readiness", lambda: {"status": "configured"})
    entered, release, finished = Event(), Event(), Event()
    newer_entered, newer_release = Event(), Event()
    original = advisor_runtime.ask_with_presentation
    scope = api.stream_scope
    cancellation = []
    preparing = scenario in {"readiness", "legacy_readiness"}
    checks = 0

    def readiness():
        nonlocal checks
        checks += 1
        if preparing and checks == 2:
            entered.set()
            assert release.wait(10)
        return {"status": "configured"}

    monkeypatch.setattr(advisor_runtime, "runtime_readiness", readiness)

    @contextmanager
    def observe(stream):
        cancellation.append(stream.cancelled)
        with scope(stream):
            yield

    def hold(message, *args, **kwargs):
        if scenario == "newer_cancelled" and "0142232" in message:
            newer_entered.set()
            assert newer_release.wait(10)
        if preparing or scenario.startswith("held_") or message != "What are the prerequisites for 0112220?":
            return original(message, *args, **kwargs)
        entered.set()
        try:
            assert release.wait(10)
            return original(message, *args, **kwargs)
        finally:
            finished.set()

    monkeypatch.setattr(api, "stream_scope", observe)
    monkeypatch.setattr(advisor_runtime, "ask_with_presentation", hold)
    if scenario.startswith("held_"):
        import asyncio
        run = api._run_message

        async def hold_response(*args, **kwargs):
            result = await run(*args, **kwargs)
            if "0112220" in args[1].message:
                entered.set()
                assert await asyncio.to_thread(release.wait, 10)
            return result

        monkeypatch.setattr(api, "_run_message", hold_response)

    server = uvicorn.Server(uvicorn.Config(app, log_level="error", lifespan="off", access_log=False))
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        url = f"http://127.0.0.1:{listener.getsockname()[1]}/api/v1/advisor/message"
        thread = Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        thread.start()
        try:
            with httpx.Client(headers=dict(advisor_client.headers), timeout=10, trust_env=False) as http:
                first = http.post(url + "/stream", json={"message": "What are the prerequisites for 0112212?"})
                first.raise_for_status()
                cid = json.loads(first.text.splitlines()[-1])["value"]["conversation_id"]
                r0 = first.headers["X-RG-Advisor-Revision"]
                headers = {"X-RG-Advisor-Revision": r0}
                if scenario.startswith("held_"):
                    _, old_transport, new_transport = scenario.split("_")
                    older_url = url + "/stream" if old_transport == "stream" else url
                    newer_url = url + "/stream" if new_transport == "stream" else url
                    with ThreadPoolExecutor(max_workers=1) as pool:
                        older = pool.submit(http.post, older_url, headers={} if old_transport == "legacy" else headers,
                                            json={"conversation_id": cid, "message": "What are the prerequisites for 0112220?"})
                        try:
                            assert entered.wait(5)
                            recovered = http.post(newer_url, headers=headers, json={
                                "conversation_id": cid, "message": "What are its prerequisites?",
                            })
                            assert recovered.status_code == 200, recovered.text
                            if new_transport == "stream":
                                final = json.loads(recovered.text.splitlines()[-1])
                                assert final["event"] == "done", final
                                payload = final["value"]
                            else:
                                payload = recovered.json()
                        finally:
                            release.set()
                        held = older.result(timeout=10)
                    assert held.status_code == 200
                    assert "0112220" in payload["text"] and "0112120" not in payload["text"]
                    accepted = recovered.headers["X-RG-Advisor-Revision"]
                    assert accepted != r0
                    followup = http.post(url, headers={"X-RG-Advisor-Revision": accepted}, json={
                        "conversation_id": cid, "message": "What are its prerequisites?",
                    })
                    assert followup.status_code == 200 and "0112220" in followup.json()["text"]
                    assert set(followup.json()) == {"conversation_id", "kind", "text"}
                    stale = http.post(url, headers=headers, json={
                        "conversation_id": cid, "message": "What are the prerequisites for 0142232?",
                    })
                    assert stale.status_code == 410
                    return
                if preparing:
                    with ThreadPoolExecutor(max_workers=1) as pool:
                        older_url = url if scenario == "legacy_readiness" else url + "/stream"
                        older = pool.submit(http.post, older_url, headers=headers, json={
                            "conversation_id": cid, "message": "What are the prerequisites for 0112220?",
                        })
                        try:
                            assert entered.wait(5)
                            newer = http.post(url + "/stream", headers=headers, json={
                                "conversation_id": cid, "message": "What are the prerequisites for 0142232?",
                            })
                            assert json.loads(newer.text.splitlines()[-1])["event"] == "done"
                            revision = newer.headers["X-RG-Advisor-Revision"]
                        finally:
                            release.set()
                        stale = older.result(timeout=10)
                    followup = http.post(url + "/stream", headers={"X-RG-Advisor-Revision": revision}, json={
                        "conversation_id": cid, "message": "What are its prerequisites?",
                    })
                    final = json.loads(followup.text.splitlines()[-1])
                    assert final["event"] == "done", final
                    assert "0142210" in final["value"]["text"] and "0112120" not in final["value"]["text"]
                    if scenario == "legacy_readiness":
                        assert stale.status_code == 409
                    else:
                        assert json.loads(stale.text.splitlines()[-1])["value"] == 409
                    return
                with http.stream("POST", url + "/stream", json={
                    "conversation_id": cid, "message": "What are the prerequisites for 0112220?",
                }, headers=headers) as old:
                    lines = old.iter_lines()
                    assert json.loads(next(lines))["event"] == "progress"
                    assert entered.wait(5)
                    assert not cancellation[1].is_set()
                    body = {"conversation_id": cid, "message": "What are the prerequisites for 0142232?"}
                    if scenario == "newer_cancelled":
                        with http.stream("POST", url + "/stream", json=body, headers=headers) as newer:
                            assert json.loads(next(newer.iter_lines()))["event"] == "progress"
                            assert newer_entered.wait(5)
                        assert cancellation[2].wait(5)
                        newer_release.set()
                        revision = r0
                    else:
                        newer = http.post(url + "/stream", json=body, headers=headers)
                        assert newer.status_code == 200 and "0142210" in newer.text
                        assert json.loads(newer.text.splitlines()[-1])["event"] == "done"
                        revision = newer.headers["X-RG-Advisor-Revision"]
                    assert cid in store._items
                    if scenario != "disconnect":
                        release.set()
                        assert finished.wait(5)
                        terminal = json.loads(list(lines)[-1])
                if scenario == "disconnect":
                    assert cancellation[1].wait(5)
                release.set()
                assert finished.wait(5)
                response = http.post(url + "/stream", json={"conversation_id": cid, "message": "What are its prerequisites?"},
                                     headers={"X-RG-Advisor-Revision": revision})
                assert response.status_code == 200
                final = json.loads(response.text.splitlines()[-1])
                assert final["event"] == "done", final
                if scenario != "disconnect":
                    assert terminal["event"] == "error" and terminal["value"] == 409
                assert ("0112220" if scenario == "newer_cancelled" else "0142210") in final["value"]["text"]
                assert "0112120" not in final["value"]["text"]
        finally:
            release.set()
            newer_release.set()
            server.should_exit = True
            thread.join(10)


@pytest.mark.parametrize("newer", [False, True])
def test_cancellation_after_worker_completion_only_reverts_its_own_turn(monkeypatch, newer):
    from threading import Event
    from src.advisor_stream import TurnStream, stream_scope

    store = advisor_runtime.ConversationStore()
    monkeypatch.setattr(advisor_runtime, "conversations", store)
    owner = "synthetic"
    cid, _, _ = advisor_runtime.ask("What are the prerequisites for 0112212?", None, owner=owner)
    stream = TurnStream(lambda *_: None, Event())
    with stream_scope(stream):
        advisor_runtime.ask("What are the prerequisites for 0112220?", cid, owner=owner)
    if newer:
        advisor_runtime.ask("What are the prerequisites for 0142232?", cid, owner=owner)
    stream.cancel()
    stream.cancel()
    _, _, text = advisor_runtime.ask("What are its prerequisites?", cid, owner=owner)
    assert ("0142210" if newer else "0112220") in text
    assert "0112120" not in text


def test_cancelled_in_flight_followup_does_not_mutate_committed_context(monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    from src.advisor_stream import TurnStream, stream_scope

    store = advisor_runtime.ConversationStore()
    monkeypatch.setattr(advisor_runtime, "conversations", store)
    owner = "synthetic"
    cid, _, _ = advisor_runtime.ask("What are the prerequisites for 0112212?", None, owner=owner)
    stream = TurnStream(lambda *_: None, Event())
    entered, release = Event(), Event()
    original = advisor_runtime._public_turn

    def held_turn(*args, **kwargs):
        result = original(*args, **kwargs)
        entered.set()
        assert release.wait(5)
        return result

    def followup():
        with stream_scope(stream):
            advisor_runtime.ask("What are the prerequisites for 0142232?", cid, owner=owner)

    monkeypatch.setattr(advisor_runtime, "_public_turn", held_turn)
    with ThreadPoolExecutor(max_workers=1) as pool:
        older = pool.submit(followup)
        try:
            assert entered.wait(5)
            stream.cancel()
        finally:
            release.set()
        with pytest.raises(InterruptedError):
            older.result(timeout=5)
    _, _, text = advisor_runtime.ask("What are its prerequisites?", cid, owner=owner)
    assert "0112220" in text and "0142210" not in text


@pytest.mark.parametrize("operation", ["newer", "opt_out", "reset", "expire"])
def test_inflight_worker_cannot_publish_over_a_newer_snapshot(monkeypatch, operation):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    from src.advisor_stream import TurnStream, stream_scope
    from src.api.schemas import AdvisorStudentPlan

    store = advisor_runtime.ConversationStore()
    monkeypatch.setattr(advisor_runtime, "conversations", store)
    owner = "synthetic"
    plan = AdvisorStudentPlan(completed_course_ids=["0112120"], desired_course_ids=["0112220"])
    base = TurnStream(lambda *_: None, Event())
    with stream_scope(base):
        cid, _, _ = advisor_runtime.ask("Can I take 0112220?", None, owner=owner, student_plan=plan)
    entered, release = Event(), Event()
    original = advisor_runtime._run_turn
    old = TurnStream(lambda *_: None, Event(), acknowledged=base.revision)
    newer = TurnStream(lambda *_: None, Event(), acknowledged=base.revision)

    def hold(*args):
        result = original(*args)
        if args[0] == "Can I take 0112212?":
            entered.set()
            assert release.wait(10)
        return result

    def followup():
        with stream_scope(old):
            advisor_runtime.ask("Can I take 0112212?", cid, owner=owner, student_plan=plan)

    monkeypatch.setattr(advisor_runtime, "_run_turn", hold)
    with ThreadPoolExecutor(max_workers=1) as pool:
        worker = pool.submit(followup)
        try:
            assert entered.wait(5)
            if operation == "reset":
                store.reset(cid, owner)
            elif operation == "expire":
                store._items[cid].touched -= advisor_runtime.SESSION_SECONDS + 1
                with pytest.raises(KeyError):
                    store.get(cid, owner)
            else:
                with stream_scope(newer):
                    if operation == "opt_out":
                        advisor_runtime.ask("What are the prerequisites for 0142232?", cid, owner=owner)
                    else:
                        updated = AdvisorStudentPlan(completed_course_ids=[], desired_course_ids=["0142232"])
                        advisor_runtime.ask("Can I take 0142232?", cid, owner=owner, student_plan=updated)
        finally:
            release.set()
        with pytest.raises((advisor_runtime.SupersededTurn, KeyError)):
            worker.result(timeout=5)
    old.cancel()
    if operation in {"reset", "expire"}:
        assert cid not in store._items
    else:
        _, session = store.get(cid, owner)
        assert session.revision == newer.revision and session.explicit_course_id == "0142232"
        assert (session.plan_fingerprint is None) == (operation == "opt_out")
        with pytest.raises(advisor_runtime.SupersededTurn):
            store.reset(cid, owner, base.revision)
        assert store.get(cid, owner)[1] is session


def test_overlapping_agent_turns_isolate_langgraph_checkpoints(monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.graph import START, StateGraph
    from langgraph.graph.message import MessagesState

    entered, release = Event(), Event()
    store = advisor_runtime.ConversationStore()
    monkeypatch.setattr(advisor_runtime, "conversations", store)
    monkeypatch.setattr(advisor_runtime, "_public_turn", lambda *args: None)

    def agent(state):
        if state["messages"][-1].content == "Older":
            entered.set()
            assert release.wait(10)
        return {}

    graph = StateGraph(MessagesState)
    graph.add_node("agent", agent)
    graph.add_edge(START, "agent")
    compiled = graph.compile(checkpointer=InMemorySaver())
    monkeypatch.setattr(advisor_runtime, "build_advisor_graph", lambda **kwargs: compiled)
    owner = "synthetic"
    cid, _, _ = advisor_runtime.ask("First", None, owner=owner)
    with ThreadPoolExecutor(max_workers=1) as pool:
        older = pool.submit(advisor_runtime.ask, "Older", cid, owner=owner)
        try:
            assert entered.wait(5)
            advisor_runtime.ask("Newer", cid, owner=owner)
        finally:
            release.set()
        with pytest.raises(advisor_runtime.SupersededTurn):
            older.result(timeout=5)
    advisor_runtime.ask("Follow-up", cid, owner=owner)
    session = store.get(cid, owner)[1]
    config = {"configurable": {"thread_id": cid}}
    state = session.graph.get_state(config)
    assert state.config["configurable"]["checkpoint_id"] == session.graph_checkpoint
    assert [msg.content for msg in state.values["messages"]] == ["First", "Newer", "Follow-up"]


@pytest.mark.parametrize("rejection", ["unauthorized", "malformed", "plan", "revision", "rate", "capacity", "readiness"])
def test_rejected_request_cannot_displace_an_admitted_turn(monkeypatch, advisor_client, rejection):
    import json
    from threading import BoundedSemaphore

    store = advisor_runtime.ConversationStore()
    monkeypatch.setattr(advisor_runtime, "conversations", store)
    owner = "proxy:synthetic-student"
    cid, _, _ = advisor_runtime.ask("Hello", None, owner=owner)
    ticket = store.admit(cid, owner)
    body = {"conversation_id": cid, "message": "What are the prerequisites for 0112212?"}
    headers = {}
    if rejection == "unauthorized":
        headers["origin"] = "https://invalid.example"
    elif rejection == "malformed":
        body["status"] = "eligible"
    elif rejection == "plan":
        body["student_plan"] = {"completed_course_ids": [], "desired_course_ids": ["9999999"]}
    elif rejection == "revision":
        headers["X-RG-Advisor-Revision"] = "f" * 32
    elif rejection == "rate":
        monkeypatch.setattr(advisor_access, "_per_actor_limit", 0)
    elif rejection == "capacity":
        monkeypatch.setattr(advisor_access, "_slots", BoundedSemaphore(0))
    elif rejection == "readiness":
        monkeypatch.setattr(advisor_runtime, "runtime_readiness", lambda: {"status": "unavailable"})
    response = advisor_client.post("/api/v1/advisor/message/stream", json=body, headers=headers)
    status = response.status_code if response.status_code != 200 else json.loads(response.text.splitlines()[-1])["value"]
    assert status == {"unauthorized": 403, "malformed": 422, "plan": 422, "revision": 410,
                      "rate": 429, "capacity": 429, "readiness": 503}[rejection]
    _, reply = advisor_runtime.ask_with_presentation(body["message"], cid, owner=owner, admission=ticket)
    assert "0112220" in reply.text


def test_rollback_preserves_order_for_delayed_requests_and_resets(monkeypatch):
    from threading import Event
    from src.advisor_stream import TurnStream, stream_scope

    store = advisor_runtime.ConversationStore()
    monkeypatch.setattr(advisor_runtime, "conversations", store)
    owner = "synthetic"
    cid, _, _ = advisor_runtime.ask("What are the prerequisites for 0112212?", None, owner=owner)
    delayed = store.issue_order()
    stream = TurnStream(lambda *_: None, Event())
    with stream_scope(stream):
        advisor_runtime.ask("What are the prerequisites for 0142232?", cid, owner=owner)
    stream.cancel()
    with pytest.raises(advisor_runtime.SupersededTurn):
        store.admit(cid, owner, order=delayed)
    with pytest.raises(advisor_runtime.SupersededTurn):
        store.reset(cid, owner, order=delayed)
    _, _, text = advisor_runtime.ask("What are its prerequisites?", cid, owner=owner)
    assert "0112220" in text and "0142210" not in text


def test_rapid_admissions_and_turn_limit_are_fenced(monkeypatch):
    store = advisor_runtime.ConversationStore()
    monkeypatch.setattr(advisor_runtime, "conversations", store)
    owner = "synthetic"
    cid, _, _ = advisor_runtime.ask("Hello", None, owner=owner)
    tickets = [store.admit(cid, owner) for _ in range(4)]
    for ticket in reversed(tickets[:-1]):
        with pytest.raises(advisor_runtime.SupersededTurn):
            advisor_runtime.ask_with_presentation("Hello", cid, owner=owner, admission=ticket)
    advisor_runtime.ask_with_presentation("Hello", cid, owner=owner, admission=tickets[-1])
    assert store.get(cid, owner)[1].turns == 2
    monkeypatch.setattr(advisor_runtime, "MAX_TURNS", 2)
    with pytest.raises(advisor_runtime.SupersededTurn):
        advisor_runtime.ask_with_presentation("Hello", cid, owner=owner, admission=tickets[0])
    assert cid in store._items
    with pytest.raises(KeyError, match="limit"):
        advisor_runtime.ask("Hello", cid, owner=owner)
    assert cid not in store._items


def test_pre_cancelled_stream_cannot_allocate_a_session(monkeypatch):
    from threading import Event
    from src.advisor_stream import TurnStream, stream_scope

    store = advisor_runtime.ConversationStore()
    monkeypatch.setattr(advisor_runtime, "conversations", store)
    stream = TurnStream(lambda *_: None, Event())
    stream.cancel()
    with stream_scope(stream), pytest.raises(InterruptedError):
        advisor_runtime.ask("Hello", None, owner="synthetic")
    assert not store._items


def test_stream_sends_verified_plan_units_then_one_validated_reply(advisor_client):
    import json
    body = {"message": "شو رأيك بالمواد اللي اخترتها؟", "student_plan": {
        "completed_course_ids": ["0112120"], "desired_course_ids": ["0112220", "0112212"],
    }}
    url = "/api/v1/advisor/message/stream"
    assert advisor_client.get("/api/v1/advisor/readiness").json()["streaming"] == "ndjson"
    response = advisor_client.post(url, json=body)
    assert response.status_code == 200 and response.headers["content-type"].startswith("application/x-ndjson")
    frames = [json.loads(line) for line in response.iter_lines()]
    assert [frame["event"] for frame in frames] == ["progress", "content", "content", "done"]
    assert [frame["sequence"] for frame in frames] == [1, 2, 3, 4]
    final = frames[-1]["value"]
    assert set(final) == {"text", "conversation_id", "kind"}
    assert all(frame["value"] in final["text"] for frame in frames[1:-1])
    assert advisor_client.post(url, json=body, headers={"Origin": "https://bad.example"}).status_code == 403
    assert advisor_client.post(url, json={**body, "status": "eligible"}).status_code == 422
    other = advisor_client.post(url, json={**body, "conversation_id": final["conversation_id"]},
                                headers={"x-rg-advisor-subject": "other"})
    assert json.loads(other.text.splitlines()[-1]) == {"event": "error", "value": 410, "sequence": 2}


def test_stream_failure_never_sends_exception_details(monkeypatch, advisor_client):
    import json

    def fail(*args, **kwargs):
        raise RuntimeError("internal provider detail")

    monkeypatch.setattr(advisor_runtime, "ask_with_presentation", fail)
    url = "/api/v1/advisor/message/stream"
    response = advisor_client.post(url, json={"message": "Hello"})
    assert [json.loads(line) for line in response.iter_lines()] == [
        {"event": "progress", "value": "checking", "sequence": 1}, {"event": "error", "value": 503, "sequence": 2},
    ]
    assert response.headers["cache-control"] == "no-store"


@pytest.mark.parametrize("disconnect", [True, False])
def test_stream_disconnect_and_timeout_stop_the_worker(monkeypatch, advisor_client, disconnect):
    import asyncio
    import importlib
    import json
    from threading import Event
    from types import SimpleNamespace
    from src.advisor_stream import check_cancelled, publish_verified
    from src.openai_provider import RequestDeadline

    api = importlib.import_module("src.api.app")
    finished = Event()
    pause = Event()

    store = advisor_runtime.ConversationStore()

    def blocked_turn(*args, **kwargs):
        try:
            publish_verified("Validated synthetic result")
            while not pause.wait(0.005):
                check_cancelled()
        finally:
            finished.set()

    async def prepare(_request):
        work = lambda **kwargs: advisor_runtime.ask_with_presentation("Review plan", None, owner="synthetic-stream", **kwargs)
        return "synthetic-stream", SimpleNamespace(conversation_id=None, student_plan=None), work, store.issue_order(), None

    monkeypatch.setattr(api, "_prepare_message", prepare)
    monkeypatch.setattr(advisor_runtime, "_public_turn", blocked_turn)
    monkeypatch.setattr(advisor_runtime, "conversations", store)
    monkeypatch.setattr(advisor_access, "configured_request_deadline",
                        lambda: RequestDeadline.start(2 if disconnect else 1))

    async def exercise():
        response = await api.advisor_message_stream(SimpleNamespace(headers={}))
        frames = response.body_iterator
        assert json.loads(await anext(frames)) == {"event": "progress", "value": "checking", "sequence": 1}
        assert json.loads(await anext(frames)) == {"event": "content", "value": "Validated synthetic result", "sequence": 2}
        if disconnect:
            await frames.aclose()
        else:
            remaining = [json.loads(frame) async for frame in frames]
            assert remaining == [{"event": "error", "value": 504, "sequence": 3}]
        assert await asyncio.to_thread(finished.wait, 2)
        assert not store._items, "A cancelled first turn must not retain its new session"

    try:
        asyncio.run(exercise())
    finally:
        pause.set()


def test_followup_uses_last_displayed_revision_after_an_unread_completion(monkeypatch, advisor_client):
    import json

    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())
    monkeypatch.setattr(advisor_runtime, "runtime_readiness", lambda: {"status": "configured"})
    url = "/api/v1/advisor/message/stream"
    first = advisor_client.post(url, json={"message": "What are the prerequisites for 0112212?"})
    cid = json.loads(first.text.splitlines()[-1])["value"]["conversation_id"]
    headers = {"X-RG-Advisor-Revision": first.headers["X-RG-Advisor-Revision"]}
    ignored = advisor_client.post(url, json={"message": "What are the prerequisites for 0142232?",
                                             "conversation_id": cid}, headers=headers)
    assert "0142210" in ignored.text
    followup = advisor_client.post(url, json={"message": "What are its prerequisites?", "conversation_id": cid},
                                  headers=headers)
    assert "0112220" in followup.text and "0142210" not in followup.text
    assert followup.headers["X-RG-Advisor-Revision"] != ignored.headers["X-RG-Advisor-Revision"]
    expired = advisor_client.post(url, json={"message": "What are its prerequisites?", "conversation_id": cid},
                                  headers={"X-RG-Advisor-Revision": "f" * 32})
    assert json.loads(expired.text.splitlines()[-1])["value"] == 410


def test_advisor_endpoint_keeps_private_state_server_side_and_clears_conversation(monkeypatch, advisor_client):
    client = advisor_client
    class FakeGraph:
        calls = []

        def invoke(self, payload, config):
            self.calls.append((payload, config))
            return {
                "course_operation_outcomes": [{"status": "blocked"}],
                "answer": "PRIVATE_RG08_SENTINEL",
                "retrieved_evidence": [{"quote": "PRIVATE_RG08_SENTINEL"}],
            }

    class FakeKnowledge:
        calls = []

        def query(self, course_id, question, language):
            self.calls.append(course_id)
            return {"api_version": "rg08_internal_v1", "course_id": course_id,
                    "student_facing": False, "answer": "", "status": "evidence_review_pending",
                    "evidence": [{"quote": "PRIVATE_RG08_SENTINEL"}]}

    knowledge = FakeKnowledge()
    graph = FakeGraph()
    monkeypatch.setattr(advisor_runtime, "build_advisor_graph", lambda **kwargs: graph)
    monkeypatch.setattr(advisor_runtime, "_knowledge_api", lambda: knowledge)
    monkeypatch.setattr(
        advisor_runtime,
        "runtime_readiness",
        lambda: {"status": "configured", "catalog": "available", "deepseek": "configured", "knowledge": "verified", "content_release": "review_pending"},
    )
    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())

    first = client.post(
        "/api/v1/advisor/message",
        json={
            "message": "What topics does this course cover?",
            "course_context": {"course_id": "0114150"},
        },
    )
    assert first.status_code == 200
    payload = first.json()
    assert set(payload) == {"conversation_id", "kind", "text"}
    assert payload["kind"] == "review"
    assert "PRIVATE_RG08_SENTINEL" not in first.text
    identifier = payload["conversation_id"]
    assert knowledge.calls == ["0114150"]

    second = client.post("/api/v1/advisor/message", json={"message": "And this course?", "conversation_id": identifier})
    assert second.status_code == 200
    assert second.json()["conversation_id"] == identifier
    third = client.post(
        "/api/v1/advisor/message",
        json={"message": "Another question", "conversation_id": identifier, "course_context": None},
    )
    assert third.status_code == 200
    assert third.json()["conversation_id"] == identifier
    assert len(graph.calls) == 2
    assert all("selected_course_id" not in call[0] for call in graph.calls)
    assert knowledge.calls == ["0114150"]
    assert all(call[1]["configurable"]["thread_id"] == identifier for call in graph.calls)

    assert client.post("/api/v1/advisor/reset", json={"conversation_id": identifier}).status_code == 204
    expired = client.post("/api/v1/advisor/message", json={"message": "Hello", "conversation_id": identifier})
    assert expired.status_code == 410


def test_am51_public_review_correlates_with_actual_knowledge_routing(monkeypatch, advisor_client):
    client = advisor_client
    class RecordingKnowledge:
        calls = []

        def query(self, course_id, question, language):
            self.calls.append((course_id, question, language))
            unsupported = "sourdough" in question
            return {
                "api_version": "rg08_internal_v1",
                "course_id": course_id,
                "student_facing": False,
                "answer": "",
                "status": "no_supported_evidence" if unsupported else "evidence_review_pending",
                "evidence": [] if unsupported else [{"quote": "PRIVATE_RG08_SENTINEL"}],
            }

    knowledge = RecordingKnowledge()
    monkeypatch.setattr(advisor_runtime, "_knowledge_api", lambda: knowledge)
    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())
    monkeypatch.setattr(
        advisor_runtime,
        "runtime_readiness",
        lambda: {"status": "configured"},
    )
    monkeypatch.setattr(
        "src.agent.intake.get_llm",
        lambda: (_ for _ in ()).throw(AssertionError("Explicit content should not call the model")),
    )
    questions = [
        ("Does course 0114150 cover intellectual property and professional ethics?", "en", None),
        ("شو مواضيع مادة 0114150؟", "ar", None),
        ("What topics does this course cover?", "en", {"course_id": "0114150"}),
        ("شو مواضيع هالمادة؟", "ar", {"course_id": "0114150"}),
        ("Which sourdough baking temperatures does course 0114150 teach?", "en", None),
    ]
    for question, language, context in questions:
        request = {"message": question}
        if context is not None:
            request["course_context"] = context
        response = client.post("/api/v1/advisor/message", json=request)
        assert response.status_code == 200
        assert set(response.json()) == {"conversation_id", "kind", "text"}
        assert response.json()["kind"] == ("unsupported" if "sourdough" in question else "review")
        assert "PRIVATE_RG08_SENTINEL" not in response.text
    assert knowledge.calls == [
        ("0114150", "شو مواضيع هالمادة؟" if language == "ar" else question, language)
        for question, language, _ in questions
    ]


def test_bilingual_relationship_and_pronoun_followup_through_advisor_http(monkeypatch, advisor_client):
    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())
    monkeypatch.setattr(advisor_runtime, "runtime_readiness", lambda: {
        "status": "configured", "catalog": "available", "deepseek": "configured",
        "knowledge": "verified", "content_release": "review_pending",
    })

    readiness = advisor_client.get("/api/v1/advisor/readiness")
    assert readiness.status_code == 200
    assert readiness.json()["content_release"] == "review_pending"

    first = advisor_client.post("/api/v1/advisor/message", json={
        "message": "شو علاقة Computer Vision بمعالجة الصور الرقمية؟",
    })
    assert first.status_code == 200
    payload = first.json()
    assert payload["kind"] == "answer"
    assert "0142443" in payload["text"] and "0142338" in payload["text"]
    assert "شارك خطتك" not in payload["text"]

    followup = advisor_client.post("/api/v1/advisor/message", json={
        "message": "وشو الفرق بينها وبين Machine Learning؟",
        "conversation_id": payload["conversation_id"],
    })
    assert followup.status_code == 200
    text = followup.json()["text"]
    assert "0142443" in text and "0142232" in text
    assert "0142338" not in text and "0142337" not in text


def test_am51_ambiguous_and_followup_conversations_keep_course_context_ephemeral(monkeypatch, advisor_client):
    client = advisor_client
    monkeypatch.setattr(advisor_access, "_per_actor_limit", 12)
    class RecordingKnowledge:
        calls = []

        def query(self, course_id, question, language):
            self.calls.append((course_id, question, language))
            return {
                "api_version": "rg08_internal_v1",
                "course_id": course_id,
                "student_facing": False,
                "answer": "",
                "status": "evidence_review_pending",
            }

    knowledge = RecordingKnowledge()
    monkeypatch.setattr(advisor_runtime, "_knowledge_api", lambda: knowledge)
    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())
    monkeypatch.setattr(advisor_runtime, "runtime_readiness", lambda: {"status": "configured"})
    monkeypatch.setattr(
        "src.agent.intake.get_llm",
        lambda: (_ for _ in ()).throw(AssertionError("These references need no model")),
    )

    def send(message, **fields):
        response = client.post("/api/v1/advisor/message", json={"message": message, **fields})
        assert response.status_code == 200
        assert set(response.json()) == {"conversation_id", "kind", "text"}
        return response.json()

    english = "What topics does this course cover?"
    arabic = "شو مواضيع هالمادة؟"
    for question in (english, arabic, "وما محتوى تلك المادة؟"):
        assert send(question, course_context=None)["kind"] == "clarification"
    assert knowledge.calls == []

    selected = send(english, course_context={"course_id": "0114150"})
    isolated = send(english, conversation_id=None)
    assert selected["kind"] == "review"
    assert isolated["kind"] == "clarification"
    assert isolated["conversation_id"] != selected["conversation_id"]

    explicit = send("Does course 0114150 cover intellectual property and professional ethics?")
    followup = send("What topics does course 0114150 cover?", conversation_id=explicit["conversation_id"])
    assert explicit["kind"] == followup["kind"] == "review"
    assert explicit["conversation_id"] == followup["conversation_id"]

    selected_arabic = send(arabic, course_context={"course_id": "0114150"})
    stale_arabic = send(arabic, conversation_id=selected_arabic["conversation_id"])
    assert selected_arabic["kind"] == "review"
    assert stale_arabic["kind"] == "clarification"
    assert selected_arabic["conversation_id"] == stale_arabic["conversation_id"]
    assert [item[1] for item in knowledge.calls] == [
        english,
        "Does course 0114150 cover intellectual property and professional ethics?",
        english,
        arabic,
    ]


def test_advisor_context_clarifies_unknown_or_malformed_course_without_graph_call(monkeypatch, advisor_client):
    client = advisor_client
    class FakeGraph:
        calls = []

        def invoke(self, payload, config):
            self.calls.append((payload, config))
            return {"course_operation_outcomes": [{"status": "blocked"}]}

    graph = FakeGraph()
    monkeypatch.setattr(advisor_runtime, "build_advisor_graph", lambda **kwargs: graph)
    monkeypatch.setattr(advisor_runtime, "_knowledge_api", lambda: object())
    monkeypatch.setattr(
        advisor_runtime,
        "runtime_readiness",
        lambda: {"status": "configured", "catalog": "available", "deepseek": "configured", "knowledge": "verified", "content_release": "review_pending"},
    )
    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())

    for course_id in ("9999999", "٠١١٤١٥٠", "not-a-course", ""):
        response = client.post(
            "/api/v1/advisor/message",
            json={
                "message": "شو مواضيع هالمادة؟",
                "course_context": {"course_id": course_id},
            },
        )
        assert response.status_code == 200
        assert response.json()["kind"] == "clarification"
        assert "approved_sources" not in response.json()

    assert graph.calls == []

    extra_nested_field = client.post(
        "/api/v1/advisor/message",
        json={
            "message": "What topics does this course cover?",
            "course_context": {"course_id": "0114150", "source_id": "private"},
        },
    )
    numeric_course_id = client.post(
        "/api/v1/advisor/message",
        json={
            "message": "What topics does this course cover?",
            "course_context": {"course_id": 114150},
        },
    )
    assert extra_nested_field.status_code == numeric_course_id.status_code == 422


def test_approved_sources_contract_rejects_unsafe_or_mismatched_citations():
    approved_sources = {
        "status": "approved",
        "course_id": "0114150",
        "release_approved": True,
        "source_use_authorized": True,
        "independent_academic_review_approved": True,
        "citations": [
            {
                "course_id": "0114150",
                "source_id": "source-0114150-v1",
                "source_title": "Reviewed course document",
                "source_classification": "project adaptation",
                "document_version": "v1",
                "section": "course topics",
                "page": 1,
                "excerpt": "Synthetic reviewed excerpt.",
                "url": "https://example.edu/course/0114150",
            }
        ],
    }
    assert ApprovedSourcesBundle.model_validate(approved_sources).course_id == "0114150"

    mismatched = {
        **approved_sources,
        "citations": [
            {**approved_sources["citations"][0], "course_id": "0142231"}
        ],
    }
    credentialed_url = {
        **approved_sources,
        "citations": [
            {**approved_sources["citations"][0], "url": "https://student:secret@example.edu"}
        ],
    }
    malformed_port = {
        **approved_sources,
        "citations": [
            {**approved_sources["citations"][0], "url": "https://example.edu:invalid"}
        ],
    }
    insecure_url = {
        **approved_sources,
        "citations": [
            {**approved_sources["citations"][0], "url": "http://example.edu/course"}
        ],
    }
    unexpected_field = {
        **approved_sources,
        "internal_evidence_id": "private",
    }
    unexpected_citation_field = {
        **approved_sources,
        "citations": [
            {**approved_sources["citations"][0], "evidence_id": "private"}
        ],
    }
    for invalid_payload in (
        mismatched,
        credentialed_url,
        malformed_port,
        insecure_url,
        unexpected_field,
        unexpected_citation_field,
    ):
        with pytest.raises(ValidationError):
            ApprovedSourcesBundle.model_validate(invalid_payload)


def test_advisor_readiness_reports_configuration_without_secrets(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-synthetic-readiness-test")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-6-luna")
    response = client.get("/api/v1/advisor/readiness")
    assert response.status_code == 200
    assert set(response.json()) == {
        "status", "catalog", "deepseek", "llm_provider", "llm_status", "llm_model",
        "knowledge", "content_release", "messaging", "streaming",
    }
    assert response.json()["streaming"] == ("ndjson" if response.json()["messaging"] == "available" else "disabled")
    assert response.json()["llm_provider"] == "openai"
    assert response.json()["llm_status"] == "configured"
    assert response.json()["llm_model"] == "gpt-6-luna"
    assert response.json()["deepseek"] == "not_used"
    assert "sk-synthetic-readiness-test" not in response.text
    assert "DEEPSEEK_API_KEY" not in response.text
    assert "RG08_INDEX" not in response.text


def test_advisor_reply_does_not_publish_positive_status_from_unverified_agent_facts():
    kind, text = advisor_runtime._reply(
        {
            "advisor_status": "ready",
            "answer": "You are eligible.",
            "checks": [{"course_id": "0420101", "status": "eligible"}],
        },
        "Can I take 0420101? I am not in my final semester.",
    )
    assert kind == "review"
    assert "eligible" not in text.lower()


def test_advisor_messaging_is_disabled_without_operator_activation(monkeypatch):
    monkeypatch.setenv("RG_ADVISOR_MESSAGING", "disabled")
    monkeypatch.setattr(advisor_runtime, "runtime_readiness", lambda: {
        "status": "configured", "content_release": "review_pending",
    })
    assert client.get("/api/v1/advisor/readiness").json()["messaging"] == "disabled"
    assert client.post("/api/v1/advisor/message", json={"message": "Hello"}).status_code == 503


def test_advisor_rejects_untrusted_headers_and_cross_origin(advisor_client):
    path = "/api/v1/advisor/message"
    assert client.post(path, json={"message": "Hello"}).status_code == 403
    assert advisor_client.post(path, headers={"origin": "https://other.example"}, json={"message": "Hello"}).status_code == 403
    assert advisor_client.post(path, content="x" * 17000, headers={"content-type": "application/json"}).status_code == 413


def test_advisor_isolates_sessions_and_limits_requests(monkeypatch, advisor_client):
    monkeypatch.setattr(advisor_runtime, "runtime_readiness", lambda: {"status": "configured"})
    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())
    monkeypatch.setattr(advisor_runtime, "build_advisor_graph", lambda **kwargs: object())
    monkeypatch.setattr(advisor_access, "_per_actor_limit", 2)
    message = "/api/v1/advisor/message"
    reset = "/api/v1/advisor/reset"
    headers = {"x-rg-advisor-subject": "different-student"}
    payload = {"message": "How do I plan my courses?"}
    first = advisor_client.post(message, json=payload).json()
    assert first["kind"] == "answer"
    payload["conversation_id"] = first["conversation_id"]
    assert advisor_client.post(message, headers=headers, json=payload).status_code == 410
    assert advisor_client.post(reset, headers=headers, json={"conversation_id": first["conversation_id"]}).status_code == 204
    again = advisor_client.post(message, json=payload)
    assert again.status_code == 200 and again.json()["conversation_id"] == first["conversation_id"]
    assert advisor_client.post(message, json=payload).status_code == 429


@pytest.mark.parametrize("question, prerequisite", [
    ("Can you give me a catalog summary of 0112212?", "Object Oriented Programming"),
    ("شو قصة مادة تراكيب البيانات 0112212؟", "برمجة كينونية"),
])
def test_agent_catalog_summary_includes_verified_prerequisites(question, prerequisite):
    kind, text = advisor_runtime._reply({
        "advisor_status": "ready", "advisor_intent": "course_information",
        "answer": "PRIVATE_SOURCE_REF",
        "resolved_course_operations": [{"operation": "course_information", "canonical_course_id": "0112212"}],
    }, question)
    assert kind == "answer" and "0112212" in text and "0112220" in text
    assert prerequisite in text and "3" in text and "PRIVATE_SOURCE_REF" not in text


def test_catalog_preview_precedes_agent_and_is_not_duplicated(monkeypatch, advisor_client):
    import json
    from src.advisor_stream import publish_catalog_preview

    class Agent:
        def invoke(self, payload, config):
            from src.advisor_stream import current_stream
            assert current_stream().previewed_courses == {"0112212"}
            publish_catalog_preview(advisor_runtime.load_catalog()[0]["0112212"], False)
            return {"advisor_status": "ready", "advisor_intent": "course_information",
                    "resolved_course_operations": [{"operation": "course_information", "canonical_course_id": "0112212"}]}

    monkeypatch.setattr(advisor_runtime, "build_advisor_graph", lambda **kwargs: Agent())
    monkeypatch.setattr(advisor_runtime, "classify_intent", lambda question: None)
    response = advisor_client.post("/api/v1/advisor/message/stream", json={
        "message": "Can you give me a catalog summary of 0112212?",
    })
    frames = [json.loads(line) for line in response.iter_lines()]
    assert [frame["event"] for frame in frames] == ["progress", "content", "done"]
    assert "0112212" in frames[1]["value"] and "3 credits" in frames[1]["value"]
    assert "0112220" in frames[-1]["value"]["text"]


def test_colloquial_catalog_introduction_recovers_from_agent_clarification(monkeypatch):
    class ClarifyingAgent:
        def invoke(self, payload, config):
            return {"needs_clarification": True}

    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())
    monkeypatch.setattr(advisor_runtime, "build_advisor_graph", lambda **kwargs: ClarifyingAgent())
    monkeypatch.setattr(advisor_runtime, "classify_intent", lambda question: None)
    owner = "synthetic"
    cid, _, _ = advisor_runtime.ask("Can I take 0142232?", None, owner=owner)
    _, kind, text = advisor_runtime.ask("شو قصة مادة تراكيب البيانات 0112212؟", cid, owner=owner)
    assert kind == "answer" and "0112220" in text and "برمجة كينونية" in text
    _, _, followup = advisor_runtime.ask("شو متطلباتها؟", cid, owner=owner)
    assert "0112220" in followup and "0142210" not in followup


def test_advisor_projects_catalog_fields_without_rendered_sources():
    kind, text = advisor_runtime._reply({
        "advisor_status": "ready", "advisor_intent": "course_information",
        "answer": "PRIVATE_SOURCE_REF",
        "resolved_course_operations": [{"operation": "course_information", "canonical_course_id": "0114150"}],
    }, "What are the credits for course 0114150?")
    assert kind == "answer" and "0114150" in text and "PRIVATE_SOURCE_REF" not in text


def test_advisor_validates_and_recomputes_each_opted_in_snapshot(monkeypatch, advisor_client):
    monkeypatch.setattr(advisor_runtime, "runtime_readiness", lambda: {"status": "configured"})
    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())

    class RejectModel:
        def invoke(self, *args, **kwargs):
            raise AssertionError("A personalized Core check needs no model call")

    monkeypatch.setattr(advisor_runtime, "build_advisor_graph", lambda **kwargs: RejectModel())
    path = "/api/v1/advisor/message"
    question = {"message": "Can I take OOP?"}
    previous = {"completed_course_ids": [], "desired_course_ids": ["0112220"]}
    response = advisor_client.post(path, json={**question, "student_plan": previous})
    assert response.status_code == 200
    first = response.json()
    assert "0112120" in first["text"] and "Missing verified prerequisites" in first["text"]
    current = {**previous, "completed_course_ids": ["0112120"]}
    followup = {**question, "conversation_id": first["conversation_id"]}
    second = advisor_client.post(path, json={**followup, "student_plan": current}).json()
    assert "0112120" in second["text"] and "Core status: eligible." in second["text"]
    assert "Core reason:" in second["text"] and "official university registration approval" in second["text"]
    assert advisor_client.post(path, json=followup).json()["kind"] == "clarification"
    for invalid in (
        {**current, "audit_result": {"status": "eligible"}},
        {**current, "completed_course_ids": ["9999999"]},
        {**current, "desired_course_ids": ["0112120"]},
        {**current, "academic_context": {"placement_exam_scores": {"computer": 101}}},
    ):
        result = advisor_client.post(path, json={**question, "student_plan": invalid})
        assert result.status_code == 422 and set(result.json()) == {"detail"}


def test_web_preserves_missing_versus_explicit_empty_exemptions():
    request = {
        "desired_course_ids": ["0120001", "0125130"],
        "academic_context": {"placement_exam_scores": {"computer": 80}},
    }
    unreported = client.post("/api/v1/eligibility/check", json=request)
    assert unreported.status_code == 200
    assert [item["status"] for item in unreported.json()["checks"]] == ["already_completed", "already_completed"]
    request["academic_context"]["exempted_course_ids"] = []
    explicit = client.post("/api/v1/eligibility/check", json=request)
    assert explicit.status_code == 200
    assert [item["status"] for item in explicit.json()["checks"]] == ["needs_review", "needs_review"]


def test_advisor_checks_placement_without_inventing_an_exemption_list(monkeypatch, advisor_client):
    monkeypatch.setattr(advisor_runtime, "runtime_readiness", lambda: {"status": "configured"})
    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())
    reply = advisor_client.post("/api/v1/advisor/message", json={
        "message": "Can I take Introduction to Information Technology?",
        "student_plan": {
            "completed_course_ids": [],
            "desired_course_ids": ["0125130"],
            "academic_context": {"placement_exam_scores": {"computer": 80}},
        },
    })
    assert reply.status_code == 200 and "exempt" in reply.json()["text"].lower()


def test_advisor_passed_hours_are_not_reused_after_opt_out(monkeypatch, advisor_client):
    monkeypatch.setattr(advisor_runtime, "runtime_readiness", lambda: {"status": "configured"})
    monkeypatch.setattr(advisor_runtime, "conversations", advisor_runtime.ConversationStore())
    path = "/api/v1/advisor/message"
    question = {"message": "How many credits have I earned so far?"}
    first = advisor_client.post(path, json={**question, "student_plan": {
        "completed_course_ids": ["0112120"], "desired_course_ids": [],
        "academic_context": {"completed_passed_credit_hours": 27},
    }}).json()
    assert "reported" in first["text"] and "27" in first["text"]
    opted_out = advisor_client.post(path, json={**question, "conversation_id": first["conversation_id"]}).json()
    assert opted_out["kind"] == "clarification"
    assert "Share your current plan" in opted_out["text"] and "27" not in opted_out["text"]
