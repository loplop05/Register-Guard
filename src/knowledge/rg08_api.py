"""RG08 v1 internal integration contract. No student-facing academic answers."""
from __future__ import annotations
import hashlib, json, os, re, threading
from pathlib import Path
from . import rg08_retrieval_first_probe as pipeline
from .rg08_full_index import check, route
from .rg08_retriever import Retriever
from .rg08_full_generation_probe import EMBEDDING, EXTRA_CORE, LOGISTICS, is_core_question

INDEX_SHA256 = '5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf'
_ROOT = Path(__file__).resolve().parents[2]
PIPELINE_SHA256 = 'cbda0a83dad6fe8eb0c2bba3f60f0164c3ddc268890d2700e8f0282f94b62c7f'


def _luna_generator(stage):
    """Adapt the pinned callback interface to the shared structured provider."""
    from src.openai_provider import (
        Stage,
        current_request_deadline,
        generate_structured_json,
        normalize_provider_error,
    )

    deadline = current_request_deadline()
    provider_stage = {
        "generation": Stage.KNOWLEDGE_GENERATION,
        "overview_recovery": Stage.OVERVIEW_RECOVERY,
    }[stage]

    def generate(prompt, schema):
        call_stage = provider_stage
        if stage == "generation" and set(schema.get("required", [])) == {"ids"}:
            call_stage = Stage.EVIDENCE_SELECTION
        try:
            return generate_structured_json(
                prompt,
                schema,
                stage=call_stage,
                deadline=deadline,
                # Retry transient provider faults here; stop the selector's
                # generic schema repair path for non-transient provider errors.
                max_retries=1,
            )
        except Exception as error:
            category = normalize_provider_error(error)
            raise TimeoutError(
                f"OpenAI generation unavailable ({category.value})."
            ) from None

    return generate


def matches_runtime_artifacts(index_path, expected_sha256):
    with Path(index_path).open("rb") as source:
        index_sha256 = hashlib.file_digest(source, "sha256").hexdigest()
    selector_sha256 = hashlib.sha256(Path(pipeline.__file__).read_bytes()).hexdigest()
    return index_sha256 == expected_sha256 and selector_sha256 == PIPELINE_SHA256

class KnowledgeAPI:
    """Instantiate once per Agent process; lazy model load, serialized queries."""
    index_sha256 = INDEX_SHA256

    def __init__(self, index_path):
        self._path = Path(index_path)
        self._index = None
        self._retriever = None
        self._lock = threading.Lock()

    def _load(self):
        if self._index is None:
            raw = self._path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != self.index_sha256:
                raise ValueError('Index differs from evaluated version')
            if hashlib.sha256(Path(pipeline.__file__).read_bytes()).hexdigest() != PIPELINE_SHA256:
                raise ValueError('Pipeline differs from evaluated version')
            index = json.loads(raw)
            if check(index)['chunks'] != 486:
                raise ValueError('Unexpected chunk count')
            self._index = index
        return self._index

    def _prepare_retriever(self, index):
        if self._retriever is None:
            self._retriever = Retriever(index['chunks'], embedding_model=EMBEDDING)

    def prepare(self):
        """Load the verified source index and encoder without running a model answer."""
        with self._lock:
            self._prepare_retriever(self._load())

    def inspect_sections(self, question):
        """Report availability for broad requests without model calls or excerpts."""
        from .rg08_academic_answer import AcademicReviewer
        from .academic_request import AcademicOperation

        if question.operation == AcademicOperation.FOCUSED:
            raise ValueError("Section inspection requires a broad question")
        try:
            result = AcademicReviewer.from_api(self, _ROOT).review(
                question, include_pinned=False, source_only=True,
            )
        except (OSError, ValueError, RuntimeError):
            return "retrieval_error"
        if result["reason"] == "limited_profile":
            return "limited_profile"
        if result["coverage"] in {"full", "partial"}:
            return "review_required"
        return "no_verified_sections"

    def query(self, course_id, question, language='ar'):
        result = dict(api_version='rg08_internal_v1', course_id=course_id if isinstance(course_id,str) else '', language=language if isinstance(language,str) else '', status='unavailable', answer='', evidence=[], source_versions=[], method='hybrid', reason='', student_facing=False, semantic_entailment_verified=False, review_required=False, profile_context=[])
        def finish(status, reason='', **kwargs):
            return {**result, 'status':status, 'reason':reason, **kwargs}
        if not isinstance(course_id,str) or not re.fullmatch('[0-9]{7}',course_id):
            return finish('invalid_course_id')
        if language not in ('ar','en') or not isinstance(question,str) or not question.strip() or len(question)>2000:
            return finish('invalid_question')
        if is_core_question(question) or EXTRA_CORE.search(question):
            return finish('core_only','Use deterministic Core')
        if LOGISTICS.search(question):
            return finish('unsupported_logistics')
        with self._lock:
            try:
                index=self._load()
            except FileNotFoundError:
                return finish('no_index','Evaluated index or pipeline missing')
            except Exception:
                return finish('invalid_index','Index or pipeline validation failed')
            try:
                r=route(index,course_id)
                if r['status']=='unknown_course': return finish('unknown_course')
                if r['status']=='profile_only': return finish('profile_only','Internal availability context only',profile_context=r['profile_context'])
                self._prepare_retriever(index)
                initial = pipeline.run(
                    index,
                    self._retriever,
                    course_id,
                    question,
                    language,
                    generate=_luna_generator("generation"),
                )
                raw, _recovery_trace = pipeline.recover_overview(
                    _ROOT,
                    index,
                    self.index_sha256,
                    course_id,
                    question,
                    language,
                    initial,
                    generate=_luna_generator("overview_recovery"),
                )
                raw_ids = raw.get('retrieved_ids') if isinstance(raw, dict) else None
                if isinstance(raw_ids, list) and all(isinstance(item, str) for item in raw_ids):
                    from src.openai_provider import current_call_ledger

                    ledger = current_call_ledger()
                    if ledger is not None:
                        ledger.record_evidence_ids([f"chunk:{item}" for item in raw_ids])
                status=raw['status']
                if status in ('no_supported_evidence','relevance_review_rejected'):
                    return finish('no_supported_evidence', 'Evidence not selected or review rejected')
                if status in ('retrieval_error','generation_unavailable','invalid_generated_evidence'):
                    return finish(status,'Internal pipeline failure')
                if status!='candidate_extractive_review_pending':
                    return finish('retrieval_error','Unexpected pipeline status')
                if raw.get('course_id')!=course_id or raw.get('student_facing') is not False or raw.get('answer')!='':
                    raise ValueError('Invalid candidate envelope')
                claims=raw.get('claims'); ids=raw.get('retrieved_ids')
                if not isinstance(claims,list) or not 1<=len(claims)<=9 or not isinstance(ids,list) or not 1<=len(ids)<=10:
                    raise ValueError('Invalid candidate evidence')
                byid={c['chunk_id']:c for c in r['chunks']}
                if len(set(ids))!=len(ids) or any(i not in byid for i in ids): raise ValueError('Invalid retrieval scope')
                evidence=[]; seen=set()
                for claim in claims:
                    cid=claim['chunk_id']; c=byid[cid]; q=claim['quote']
                    if cid not in ids or not isinstance(q,str) or not q.strip() or q not in c['text'] or claim['text']!=q or claim['source_context']!=c['text']:
                        raise ValueError('Evidence mismatch')
                    if (cid,q) in seen: continue
                    seen.add((cid,q))
                    # Reconstruct provenance from pinned index, not model output.
                    e={k:c.get(k) for k in ('chunk_id','course_id','section_id','source_file','source_pages','source_line_ranges','original_source_sha256','active_pdf_sha256','active_pdf_page','source_class','citation_kind','content_scope','schedule_scope','official_university_document','provenance_is_original_page_exact','recorded_original_course_id')}
                    e.update(text=q,quote=q,source_context=c['text'],score=None)
                    evidence.append(e)
                return finish('evidence_review_pending','Internal candidate; relevance and coverage not independently verified',evidence=evidence,source_versions=sorted({e['active_pdf_sha256'] for e in evidence}),review_required=True)
            except Exception:
                return finish('retrieval_error','Internal evidence validation or runtime failure')


class RecoveredCandidateAPI(KnowledgeAPI):
    """Pinned research index. Web evaluation can only use the gated local mode."""
    index_sha256 = "33a45ecde0c581ca687ea8d60561995cbaa78b4e7321f854d660bb5796f27c2c"

    def _prepare_retriever(self, index):
        if self._retriever is not None:
            return
        from .rg08_verified_snapshot import snapshot_bytes, verified_chunks

        chunks = verified_chunks(_ROOT, index, self.index_sha256)
        projection = os.getenv("RG08_VERIFIED_SNAPSHOT")
        if projection:
            # Recreate the allowlist from current source bytes before using it.
            # An operator-supplied list cannot add evidence or override a rejection.
            path = Path(projection)
            expected = snapshot_bytes(index, self.index_sha256, chunks)
            if not path.is_absolute() or path.read_bytes() != expected:
                raise ValueError("Verified retrieval projection does not match the current sources")
        self._retriever = Retriever(chunks, embedding_model=EMBEDDING)

    def query(self, course_id, question, language="ar"):
        from .rg08_evidence_validation import validate_evidence

        result = super().query(course_id, question, language)
        if result["status"] != "evidence_review_pending":
            return result

        # Never pass a selector claim to the review layer without checking the
        # bound PDF and metadata for this revision. A review decision is separate.
        index = self._load()
        checked = [item for item in result["evidence"] if validate_evidence(
            _ROOT, index, course_id, item, index_sha256=self.index_sha256,
        )["technical_integrity"] == "verified"]
        if not checked:
            return result | {
                "status": "no_supported_evidence", "reason": "No evidence passed technical validation",
                "evidence": [], "source_versions": [], "review_required": False,
            }
        return result | {
            "evidence": checked, "source_versions": sorted({item["active_pdf_sha256"] for item in checked}),
        }
