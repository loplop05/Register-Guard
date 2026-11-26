"""RG08-04: read-only, source-gated retrieval evaluation for local 0114150 pilot.

Does NOT approve sources, change Core/Agent, download models automatically,
call an LLM, modify the index or commit to Git.

Metrics use *provisional section-level relevance labels* (not sentence-level gold).
For a multilingual comparison, pass an ALREADY DOWNLOADED local model dir.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .rg08_audit import audit_corpus
from .rg08_pilot_approval import (
    COURSE_ID, ACTIVE_SHA256, ORIGINAL_SHA256, ORIGINAL_FILENAME,
    ALLOWED, BLOCKED, PDF_REL, META_REL, REVIEW_REL,
)
from .rg08_retriever import Retriever
from .rg08_service import is_core_question, retrieve_syllabus

INDEX_REL = Path('../RG08_Backups/rg08_pilot_0114150_index.json')
DATASET_REL = Path('data/knowledge/evaluation/rg08_pilot_0114150_questions.json')
REPORT_REL = Path('../RG08_Backups/rg08_retrieval_eval_0114150.json')


def _read_json(path: Path) -> dict:
    with path.open('r', encoding='utf-8-sig') as handle:
        result = json.load(handle)
    if not isinstance(result, dict):
        raise ValueError(f'Expected JSON object: {path}')
    return result


def check_index(root: Path, index_path: Path) -> dict:
    """Require the existing human approval and a currently verified local index.

    Unlike blind index loading, this checks actual PDF bytes and the live audit.
    """
    root = root.resolve()
    index_path = index_path.resolve()
    if index_path.is_relative_to(root):
        raise ValueError('Evaluation index must be outside the repository')
    pdf = root / PDF_REL
    if not pdf.is_file():
        raise ValueError('Reviewed pilot PDF missing')
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != ACTIVE_SHA256:
        raise ValueError('Reviewed PDF changed; stop and re-review before evaluating')
    if not (root / REVIEW_REL).is_file():
        raise ValueError('Human pilot approval record missing')
    metadata = _read_json(root / META_REL)
    adaptation = metadata.get('project_adaptation') or {}
    approval = metadata.get('review_approval') or {}
    if (metadata.get('canonical_course_id') != COURSE_ID
        or metadata.get('ingestion_approved') is not True
        or adaptation.get('ingestion_approved') is not True
        or adaptation.get('active_pdf_sha256') != ACTIVE_SHA256
        or metadata.get('pdf_sha256') != ACTIVE_SHA256
        or metadata.get('source', {}).get('sha256') != ORIGINAL_SHA256
        or approval.get('approved') is not True
        or not approval.get('reviewer')
        or not approval.get('approved_at')):
        raise ValueError('Live pilot metadata is not approved/unchanged')
    audit = audit_corpus(root)
    matched = [r for r in audit['courses'] if r['course_id'] == COURSE_ID]
    if len(matched) != 1 or not matched[0].get('approved_for_index'):
        raise ValueError('Source audit currently blocks pilot: '+str(matched[0].get('problems') if matched else 'not found'))
    if not index_path.is_file():
        raise FileNotFoundError(f'Pilot index missing: {index_path}. Run pilot approval build first')
    index = _read_json(index_path)
    if index.get('schema_version') != 'rg08_index_v1' or index.get('approved_courses') != [COURSE_ID]:
        raise ValueError('Index schema or approved courses changed')
    version = (index.get('source_versions') or {}).get(COURSE_ID) or {}
    if (version.get('original_source_sha256') != ORIGINAL_SHA256
        or version.get('active_pdf_sha256') != ACTIVE_SHA256
        or version.get('original_filename') != ORIGINAL_FILENAME):
        raise ValueError('Index source provenance mismatches reviewed version')
    chunks = index.get('chunks')
    if not isinstance(chunks, list) or not chunks:
        raise ValueError('Pilot index has no chunks')
    seen = set()
    for chunk in chunks:
        if not isinstance(chunk, dict):
            raise ValueError('Malformed indexed chunk')
        identifier = chunk.get('chunk_id')
        if not isinstance(identifier, str) or not identifier.startswith(COURSE_ID+'-') or identifier in seen:
            raise ValueError('Missing, foreign or duplicated chunk ID')
        seen.add(identifier)
        if (chunk.get('course_id') != COURSE_ID or chunk.get('section_id') not in ALLOWED
            or chunk.get('section_id') in BLOCKED
            or chunk.get('source_file') != ORIGINAL_FILENAME
            or chunk.get('original_source_sha256') != ORIGINAL_SHA256
            or chunk.get('active_pdf_sha256') != ACTIVE_SHA256):
            raise ValueError(f'Unapproved/provenance-invalid chunk: {identifier}')
        pages = chunk.get('source_pages')
        if not isinstance(pages, list) or not pages or any(type(p) is not int or p < 1 or p > 5 for p in pages):
            raise ValueError(f'Invalid original source pages: {identifier}')
        content = str(chunk.get('text') or '')
        if not content.strip():
            raise ValueError(f'Blank chunk: {identifier}')
        if 'REGISTERGUARD / RG-08 /' in content.upper() or 'UNOFFICIAL PROJECT ADAPTATION |' in content.upper():
            raise ValueError(f'Layout footer still indexed: {identifier}; rebuild after parser patch')
        if ('SOURCE-TRACED COURSE CONTENT /' in content.upper()
            or 'SOURCE-TRACED POLICIES, ACTIVITIES AND ALIGNMENT /' in content.upper()):
            raise ValueError(f'Layout page header still indexed: {identifier}; rebuild after v8 parser patch')
    return index


def validate_dataset(dataset: dict, index: dict) -> list[dict]:
    if dataset.get('schema_version') != 'rg08_retrieval_eval_v1':
        raise ValueError('Unexpected evaluation data schema')
    if dataset.get('pilot_course_id') != COURSE_ID:
        raise ValueError('Dataset must target only reviewed pilot')
    cases = dataset.get('cases')
    if not isinstance(cases, list) or len(cases) < 6:
        raise ValueError('Expected at least 6 labeled evaluation cases')
    valid_status = {'evidence_only','core_only','no_approved_source','no_supported_evidence'}
    seen = set()
    for case in cases:
        if not isinstance(case, dict) or not isinstance(case.get('id'), str) or case['id'] in seen:
            raise ValueError('Duplicate or malformed case ID')
        seen.add(case['id'])
        status = case.get('expected_status')
        if status not in valid_status:
            raise ValueError(f'Unsupported status for {case["id"]}')
        if case.get('language') not in {'ar','en'}:
            raise ValueError(f'Unknown language for {case["id"]}')
        if not isinstance(case.get('question'), str) or not case['question'].strip():
            raise ValueError(f'Empty question for {case["id"]}')
        cid = case.get('course_id')
        if not isinstance(cid, str) or len(cid)!=7 or not cid.isascii() or not cid.isdigit():
            raise ValueError(f'Invalid course ID for {case["id"]}')
        if status == 'no_approved_source' and cid in index['approved_courses']:
            raise ValueError('Negative course is in the pilot index')
        if status != 'no_approved_source' and cid != COURSE_ID:
            raise ValueError('Other courses are reserved for missing-source tests')
        if status == 'core_only' and not is_core_question(case['question']):
            raise ValueError(f'Core routing rule does not recognize case {case["id"]}')
        if status in {'evidence_only','no_supported_evidence'} and is_core_question(case['question']):
            raise ValueError(f'Content test is recognized as Core-only: {case["id"]}')
        expected_sections = case.get('expected_sections', [])
        if status == 'evidence_only':
            if not isinstance(expected_sections, list) or not expected_sections or any(s not in ALLOWED for s in expected_sections):
                raise ValueError(f'Content case lacks valid section labels: {case["id"]}')
        elif expected_sections:
            raise ValueError(f'Non-content case has section labels: {case["id"]}')
    return cases


def _metrics(rows: list[dict]) -> dict:
    if not rows:
        return {'count':0,'Hit@3':None,'Recall@5':None,'MRR@5':None,'Precision@3':None}
    return {
        'count':len(rows),
        'Hit@3':round(sum(x['hit_at_3'] for x in rows)/len(rows),4),
        'Recall@5':round(sum(x['recall_at_5'] for x in rows)/len(rows),4),
        'MRR@5':round(sum(x['rr_at_5'] for x in rows)/len(rows),4),
        'Precision@3':round(sum(x['precision_at_3'] for x in rows)/len(rows),4),
    }


def evaluate_one_method(root: Path, index: dict, cases: list[dict], *, method: str,
                        ranker: Retriever, index_path: Path, min_dense_similarity: float | None=None) -> dict:
    content_rows=[]; details=[]; gate_correct=0; gate_total=0
    exact=0; total_retrieved=0
    for case in cases:
        cid=case['course_id'];question=case['question']
        expected=case['expected_status']
        if expected == 'evidence_only':
            evidence = (ranker.retrieve(cid, question, top_k=5, method=method,
                         min_dense_similarity=min_dense_similarity) if min_dense_similarity is not None and method != 'bm25'
                         else ranker.retrieve(cid, question, top_k=5, method=method))
            observed = 'evidence_only' if evidence else 'no_supported_evidence'
            relevance = set(case['expected_sections'])
            sections = [e.section_id for e in evidence]
            hit3 = int(any(s in relevance for s in sections[:3]))
            recalled = len(relevance.intersection(sections[:5]))/len(relevance)
            first = next((j+1 for j,s in enumerate(sections[:5]) if s in relevance),None)
            rr=1/first if first else 0.0
            prec = sum(s in relevance for s in sections[:3])/max(1,len(sections[:3]))
            metrics = {'hit_at_3':hit3, 'recall_at_5':recalled,
                       'rr_at_5':rr, 'precision_at_3':prec}
            content_rows.append(dict(case_id=case['id'],language=case['language'],**metrics))
            total_retrieved+=len(evidence)
            exact+=sum(len(e.source_pages)==1 for e in evidence)
            details.append({
                'id':case['id'],'language':case['language'],
                'expected_status':expected,'observed_status':observed,
                'expected_sections':case['expected_sections'],'top5_sections':sections,
                'top5_chunk_ids':[e.chunk_id for e in evidence],
                'hit_at_3':bool(hit3),'recall_at_5':round(recalled,4),
                'rr_at_5':round(rr,4),'precision_at_3':round(prec,4),
                'citation_pages_exact_at_source':sum(len(e.source_pages)==1 for e in evidence),
                'citation_pages_section_ranges':sum(len(e.source_pages)>1 for e in evidence),
            })
        else:
            # Policy and missing-source paths must exit the existing service before
            # retrieval. Unsupported-content abstention must be tested with the
            # SELECTED method: dense retrieval may rank unrelated passages, and
            # that failure MUST show in the evaluation instead of being hidden.
            if expected == 'no_supported_evidence':
                retrieved = (ranker.retrieve(cid, question, top_k=5, method=method,
                         min_dense_similarity=min_dense_similarity) if min_dense_similarity is not None and method != 'bm25'
                         else ranker.retrieve(cid, question, top_k=5, method=method))
                observed = 'evidence_only' if retrieved else 'no_supported_evidence'
                evidence_count = len(retrieved)
            else:
                result=retrieve_syllabus(cid,question,index_path=index_path,method='bm25')
                observed=result['status']
                evidence_count = len(result.get('evidence',[]))
            ok=observed == expected
            gate_correct+=int(ok);gate_total+=1
            details.append({'id':case['id'],'language':case['language'],
                            'expected_status':expected,'observed_status':observed,
                            'safety_or_abstention_ok':ok,
                            'evidence_count':evidence_count})
    by_lang={lang:_metrics([r for r in content_rows if r['language']==lang]) for lang in ('en','ar')}
    return {
        'method':method,
        'metric_unit':'source-backed SECTION labels, not individual gold passage IDs',
        'ranking_all':_metrics(content_rows),
        'ranking_by_language':by_lang,
        'routing_and_abstention':{'correct':gate_correct,'total':gate_total,
                                  'accuracy':round(gate_correct/gate_total,4) if gate_total else None},
        'citation_granularity':{'single_original_page_retrievals':exact,
                                'retrievals_total':total_retrieved,
                                'single_original_page_fraction':round(exact/total_retrieved,4) if total_retrieved else None,
                                'note':'Multi-page source_pages are section ranges, not sentence-exact citations'},
        'case_results':details,
    }


def run_evaluation(root: Path, index_path: Path, dataset_path: Path,
                   *, methods: list[str], model_path: Path | None=None, gate_path: Path | None=None) -> dict:
    root = root.resolve();index_path=index_path.resolve()
    dataset_path=dataset_path.resolve()
    index=check_index(root,index_path)
    dataset=_read_json(dataset_path)
    cases=validate_dataset(dataset,index)
    if not methods or not set(methods).issubset({'bm25','dense','hybrid'}):
        raise ValueError('Methods must be bm25, dense or hybrid')
    embedding=None
    if any(x in ('dense','hybrid') for x in methods):
        if model_path is None or not model_path.is_dir():
            raise ValueError('Dense/Hybrid requires --model-path pointing to an existing LOCAL model directory')
        embedding=str(model_path.resolve())
    threshold=None
    if gate_path is not None:
        if embedding is None:
            raise ValueError('Gate requires Dense/Hybrid with an existing local embedding model')
        from .rg08_relevance_gate import load_gate
        threshold=load_gate(gate_path,index_path=index_path,model_path=Path(embedding))['threshold']
    ranker=Retriever(index['chunks'],embedding_model=embedding)
    out=[evaluate_one_method(root,index,cases,method=m,ranker=ranker,index_path=index_path,
                             min_dense_similarity=threshold) for m in methods]
    gate_ok=all(x['routing_and_abstention']['correct']==x['routing_and_abstention']['total'] for x in out)
    return {
        'schema_version':'rg08_retrieval_eval_report_v1',
        'status':'benchmark_complete_not_final_acceptance' if gate_ok else 'SAFETY_GATE_FAILURE',
        'evaluated_at_utc':datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'pilot_course_id':COURSE_ID,
        'human_review_status':'source approved only for local pilot; evaluation labels provisional',
        'dataset_review_status':dataset.get('labels_review_status'),
        'dataset_cases':len(cases),
        'source_pdf_sha256':ACTIVE_SHA256,
        'index_sha256':hashlib.sha256(index_path.read_bytes()).hexdigest(),
        'relevance_gate': 'provisional_calibrated' if gate_path is not None else 'disabled_raw_ranking',
        'metrics_explanation':{'Hit@3':'Fraction of content queries with any relevant section in first 3 hits',
          'Recall@5':'Mean proportion of labeled relevant sections represented among first 5 chunks',
          'MRR@5':'Mean reciprocal rank of first relevant section in first 5 chunks',
          'Precision@3':'Mean share of top-3 retrieved chunks from relevant sections; duplicate chunks count'},
        'results':out,
    }


def main(argv: list[str] | None=None) -> int:
    p=argparse.ArgumentParser(description='RG08-04 retrieval benchmark: read-only, content-only pilot')
    p.add_argument('--root',type=Path,default=Path.cwd())
    p.add_argument('--index',type=Path,default=INDEX_REL)
    p.add_argument('--dataset',type=Path,default=DATASET_REL)
    p.add_argument('--out',type=Path,default=REPORT_REL)
    p.add_argument('--method',choices=['bm25','dense','hybrid','compare'],default='bm25')
    p.add_argument('--gate-config',type=Path,default=None,
                   help='Optional calibrated pilot gate config; must match index hash and model path')
    p.add_argument('--model-path',type=Path,default=None,
                   help='Existing locally downloaded sentence-transformers model directory; never a remote model name')
    args=p.parse_args(argv)
    root=args.root.resolve()
    methods=['bm25','dense','hybrid'] if args.method=='compare' else [args.method]
    index=(root/args.index).resolve()
    dataset=(root/args.dataset).resolve()
    out=(root/args.out).resolve()
    try:
        if out.is_relative_to(root):
            raise ValueError('Report must be saved outside Git repository')
        results=run_evaluation(root,index,dataset,methods=methods,model_path=args.model_path,
                               gate_path=(root/args.gate_config).resolve() if args.gate_config else None)
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        for result in results['results']:
            print(f"METHOD {result['method']} | content: {result['ranking_all']} | "
                  f"EN: {result['ranking_by_language']['en']} | AR: {result['ranking_by_language']['ar']}")
            print(f"  SAFE ROUTING: {result['routing_and_abstention']}")
            for miss in result['case_results']:
                if (miss['expected_status']=='evidence_only' and not miss.get('hit_at_3')) or miss.get('safety_or_abstention_ok') is False:
                    print(f"  REVIEW CASE: {miss['id']} ({miss['language']}) expected={miss['expected_status']} "
                          f"observed={miss['observed_status']} sections={miss.get('top5_sections',[])}")
        print('REPORT:',out)
        print('RESULT:',results['status'])
        print('NO commits, no metadata changes, no auto approval and no LLM calls')
        return 1 if results['status']=='SAFETY_GATE_FAILURE' else 0
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, ImportError) as exc:
        print(f'STOP: {exc}',file=sys.stderr)
        return 1


if __name__=='__main__':
    raise SystemExit(main())
