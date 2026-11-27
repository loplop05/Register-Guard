"""RG08-04 read-only multilingual cross-encoder diagnostic for approved course 0114150.

Does NOT install/alter a relevance gate, approve materials, change the index,
run an LLM, or touch Core/Agent/Git. Scores are not probabilities.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from .rg08_evaluation import DATASET_REL, INDEX_REL, check_index, validate_dataset
from .rg08_pilot_approval import COURSE_ID
from .rg08_relevance_gate import CALIBRATION_REL, HOLDOUT_REL, _validate_probes

SCHEMA = 'rg08_reranker_diagnostic_v1'
REPORT_REL = Path('../RG08_Backups/rg08_reranker_diagnostics_0114150.json')


def read(path: Path) -> dict:
    with path.open('r', encoding='utf-8-sig') as handle:
        obj = json.load(handle)
    if not isinstance(obj, dict):
        raise ValueError(f'Expected JSON object: {path}')
    return obj


def _normal(q: str) -> str:
    return q.strip().casefold()


def validate_probe_sets(cal: dict, held: dict, benchmark: dict) -> tuple[list[str], list[str], list[str], list[str]]:
    pos, neg = _validate_probes(cal, 'calibration')
    hpos, hneg = _validate_probes(held, 'holdout')
    groups = [set(map(_normal, x)) for x in (pos, neg, hpos, hneg)]
    # No calibration/train leakage from the untouched, independent holdout or benchmark.
    benchmark_qs = {_normal(c['question']) for c in benchmark['cases']}
    if any(len(g) != len(qs) for g, qs in zip(groups, (pos,neg,hpos,hneg))):
        raise ValueError('Duplicate query within a probe group')
    if any(groups[i] & groups[j] for i in range(4) for j in range(i+1,4)):
        raise ValueError('Overlapping calibration and holdout probes')
    if any(g & benchmark_qs for g in groups):
        raise ValueError('Benchmark probe leakage')
    return pos, neg, hpos, hneg


def summarize(scores: list[float]) -> dict:
    if not scores or any(not math.isfinite(x) for x in scores):
        raise ValueError('Empty or non-finite scores')
    return {'count':len(scores),'min':round(min(scores),6),
            'max':round(max(scores),6),
            'mean':round(sum(scores)/len(scores),6)}


def score_pieces(model, queries: list[str], chunks: list[dict], *, batch_size: int = 16) -> list[list[float]]:
    if not chunks:
        raise ValueError('No indexed chunks')
    all_pairs = [(q, chunk['text']) for q in queries for chunk in chunks]
    # CrossEncoder scores may be unbounded logits. NEVER call them probabilities.
    values = model.predict(all_pairs, batch_size=batch_size, show_progress_bar=False)
    values = [float(x) for x in values]
    if len(values) != len(all_pairs) or any(not math.isfinite(v) for v in values):
        raise ValueError('Reranker returned wrong count or non-finite values')
    size=len(chunks)
    return [values[i:i+size] for i in range(0,len(values),size)]


def classification_summary(pos: list[float], neg: list[float],
                           hpos: list[float], hneg: list[float], margin: float = 0.0) -> dict:
    """Cal-only candidate; independent holdout never used in threshold selection."""
    cp, cn = summarize(pos),summarize(neg)
    hp, hn = summarize(hpos),summarize(hneg)
    gap=cp['min']-cn['max']
    # Ranking diagnostic only. Do not enable service even for apparent perfect separation.
    candidate=(cn['max']+cp['min'])/2 if gap>=margin and gap>0 else None
    # Separate 'strict negative blocker' yields positive-retention diagnostics even when overlap.
    conservative=math.nextafter(max(neg),math.inf)
    retention=sum(x>=conservative for x in pos)
    holdout_positive=sum(x>=conservative for x in hpos)
    holdout_negative=sum(x<conservative for x in hneg)
    if candidate is None:
        status='NOT_SEPARABLE_DIAGNOSTIC_ONLY'
        held_metrics=None
    else:
        held_pos_ok=sum(x>=candidate for x in hpos)
        held_neg_ok=sum(x<candidate for x in hneg)
        held_metrics={'positive_correct':held_pos_ok,'positive_total':len(hpos),
                      'negative_correct':held_neg_ok,'negative_total':len(hneg)}
        status=('HOLDOUT_SEPARATED_DIAGNOSTIC_ONLY' if
                held_pos_ok==len(hpos) and held_neg_ok==len(hneg) else
                'HOLDOUT_FAILED_DIAGNOSTIC_ONLY')
    return {
        'calibration_positive':cp,'calibration_negative':cn,
        'holdout_positive':hp,'holdout_negative':hn,
        'calibration_gap':round(gap,6),
        'candidate_threshold_for_diagnostics_only':round(candidate,6) if candidate is not None else None,
        'holdout_candidate_metrics':held_metrics,
        'calibration_no_false_positive_threshold':round(conservative,6),
        'calibration_positive_retained_at_no_false_positive_threshold':f'{retention}/{len(pos)}',
        'holdout_positive_retained_at_calibration_threshold':f'{holdout_positive}/{len(hpos)}',
        'holdout_negative_rejected_at_calibration_threshold':f'{holdout_negative}/{len(hneg)}',
        'status':status,
    }


def _rank_cases(model, cases: list[dict], chunks: list[dict]) -> dict:
    # Ranking only: does not assert an abstention decision or service readiness.
    content=[c for c in cases if c['expected_status']=='evidence_only']
    questions=[c['question'] for c in content]
    matrices=score_pieces(model,questions,chunks)
    report=[]
    for case, scores in zip(content, matrices):
        ranked=sorted(range(len(chunks)),key=lambda i:(-scores[i],chunks[i]['chunk_id']))
        top=ranked[:5]
        sections=[chunks[i]['section_id'] for i in top]
        relevant=set(case['expected_sections'])
        first=next((i+1 for i,s in enumerate(sections) if s in relevant),None)
        report.append({'id':case['id'],'language':case['language'],
                       'hit_at_3':any(s in relevant for s in sections[:3]),
                       'recall_at_5':round(len(set(sections)&relevant)/len(relevant),4),
                       'mrr_at_5':round(1/first if first else 0,4),
                       'top5_sections':sections,
                       'top5_chunk_ids':[chunks[i]['chunk_id'] for i in top]})
    summary={}
    for language in ('en','ar','all'):
        rows=[x for x in report if language=='all' or x['language']==language]
        summary[language]={'count':len(rows),
                           'Hit@3':round(sum(x['hit_at_3'] for x in rows)/len(rows),4) if rows else None,
                           'Recall@5':round(sum(x['recall_at_5'] for x in rows)/len(rows),4) if rows else None,
                           'MRR@5':round(sum(x['mrr_at_5'] for x in rows)/len(rows),4) if rows else None}
    return {'metrics':summary,'case_results':report}


def run(root: Path, index_path: Path, model_path: Path, out: Path) -> dict:
    root=root.resolve();index_path=index_path.resolve();model_path=model_path.resolve();out=out.resolve()
    if out.is_relative_to(root):
        raise ValueError('Diagnostic report must be OUTSIDE the repository')
    if not model_path.is_dir() or model_path.is_relative_to(root):
        raise ValueError('Use a locally downloaded reranker model OUTSIDE the repo')
    if not (model_path/'config.json').is_file():
        raise ValueError('Reranker config.json missing; download the full model first')
    if not ((model_path/'model.safetensors').is_file() or (model_path/'pytorch_model.bin').is_file()):
        raise ValueError('Reranker weights missing')
    idx=check_index(root,index_path)
    chunks=idx['chunks']
    cal=read(root/CALIBRATION_REL)
    held=read(root/HOLDOUT_REL)
    benchmark=read(root/DATASET_REL)
    cases=validate_dataset(benchmark,idx)
    pos,neg,hpos,hneg=validate_probe_sets(cal,held,benchmark)
    # Import only after verifying all inputs. Local files only; no inference service.
    from sentence_transformers import CrossEncoder
    model=CrossEncoder(str(model_path),device='cpu')
    queries=pos+neg+hpos+hneg
    scores=[max(row) for row in score_pieces(model,queries,chunks)]
    n0,n1,n2,n3=map(len,(pos,neg,hpos,hneg))
    a=scores[:n0];b=scores[n0:n0+n1];c=scores[n0+n1:n0+n1+n2];d=scores[n0+n1+n2:]
    calibration=classification_summary(a,b,c,d,margin=0.02)
    ranking=_rank_cases(model,cases,chunks)
    report={
        'schema_version':SCHEMA,
        'status':'DIAGNOSTIC_ONLY_NOT_INSTALLED',
        'pilot_course_id':COURSE_ID,
        'index_sha256':hashlib.sha256(index_path.read_bytes()).hexdigest(),
        'reranker_model_dir':str(model_path),
        'evaluated_at_utc':datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'calibration':calibration,
        'ranking':ranking,
        'interpretation':[
            'Raw cross-encoder scores are not probabilities; no universal threshold is valid.',
            'Section-level ranking labels are provisional; no passage-level relevance certification.',
            'Holdout did not select the threshold and must not be reused for tuning.',
            'Reranker is a diagnostic experiment, NOT connected to retrieval service or LLM.',
            'Existing E5 gate remains uninstalled and Dense/Hybrid still fail closed.',
        ],
    }
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('RERANKER RANKING:',json.dumps(ranking['metrics'],ensure_ascii=False))
    print('RERANKER CALIBRATION:',calibration['status'],'gap=',calibration['calibration_gap'])
    print('DIAGNOSTIC_ONLY; no new gate was installed')
    print('REPORT:',out)
    return report


def main(argv=None) -> int:
    p=argparse.ArgumentParser(description='RG08-04 cross-encoder diagnostic ONLY; no gate/LLM changes')
    p.add_argument('--root',type=Path,default=Path.cwd())
    p.add_argument('--index',type=Path,default=INDEX_REL)
    p.add_argument('--model-path',type=Path,required=True)
    p.add_argument('--out',type=Path,default=REPORT_REL)
    a=p.parse_args(argv)
    try:
        run(a.root,a.root/a.index,a.root/a.model_path,a.root/a.out)
        return 0
    except (OSError,ValueError,KeyError,TypeError,RuntimeError,ImportError) as exc:
        print('STOP:',exc,file=sys.stderr)
        return 1

if __name__=='__main__':
    raise SystemExit(main())
