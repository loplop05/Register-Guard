"""RG08-04 experimental open-set relevance gate (pilot 0114150 only).

A cosine similarity score is NOT a calibrated probability. The explicit local
calibration + independent holdout are diagnostic safeguards, not guarantees.
No automatic approval, indexing, HTTP calls, Git, Core, Agent, or LLM work.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

from .rg08_pilot_approval import COURSE_ID

SCHEMA = 'rg08_pilot_relevance_gate_v1'
CALIBRATION_REL = Path('data/knowledge/evaluation/rg08_pilot_0114150_calibration.json')
HOLDOUT_REL = Path('data/knowledge/evaluation/rg08_pilot_0114150_holdout.json')
INDEX_REL = Path('../RG08_Backups/rg08_pilot_0114150_index.json')
GATE_REL = Path('../RG08_Backups/rg08_gate_0114150.json')
DIAG_REL = Path('../RG08_Backups/rg08_gate_diagnostics_0114150.json')


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read(path: Path) -> dict:
    obj=json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(obj,dict): raise ValueError(f'Expected JSON object: {path}')
    return obj


def load_gate(path: Path, *, index_path: Path, model_path: Path) -> dict:
    """Fail closed on stale/malformed gates, mismatched index or model location."""
    cfg=_read(Path(path))
    if (cfg.get('schema_version') != SCHEMA
        or cfg.get('pilot_course_id') != COURSE_ID
        or cfg.get('index_sha256') != _sha(Path(index_path))
        or cfg.get('model_path') != str(Path(model_path).resolve())
        or cfg.get('calibration_status') != 'separated_provisional'):
        raise ValueError('Relevance gate missing, stale, unapproved or wrong-model; abstain')
    t=cfg.get('threshold')
    if not (type(t) in (float,int) and math.isfinite(t) and -1 < t < 1):
        raise ValueError('Invalid relevance threshold; abstain')
    if not (cfg.get('calibration_positive_count',0)>=8
            and cfg.get('calibration_negative_count',0)>=8):
        raise ValueError('Insufficient calibration sample count; abstain')
    low=cfg.get('calibration_positive_min')
    high=cfg.get('calibration_negative_max')
    if not (type(low) in (int,float) and type(high) in (int,float)
            and math.isfinite(low) and math.isfinite(high)
            and high < t < low and low-high >= 0.02):
        raise ValueError('Calibration has no safe score gap; abstain')
    return cfg


def _validate_probes(probes: dict, label: str) -> tuple[list[str],list[str]]:
    if probes.get('schema_version') != 'rg08_gate_probes_v1' or probes.get('pilot_course_id') != COURSE_ID:
        raise ValueError(f'{label}: invalid probe version/course')
    pos=probes.get('positive_queries');neg=probes.get('negative_queries')
    if (not isinstance(pos,list) or not isinstance(neg,list)
        or len(pos)<8 and label=='calibration'
        or len(neg)<8 and label=='calibration'
        or any(not isinstance(x,str) or not x.strip() for x in (pos or [])+(neg or []))):
        raise ValueError(f'{label}: invalid probe queries')
    if set(q.casefold().strip() for q in pos).intersection(q.casefold().strip() for q in neg):
        raise ValueError(f'{label}: overlapping positive/negative queries')
    return pos,neg


def _score(ranker, course_id: str, query: str) -> float:
    ids=[i for i,x in enumerate(ranker.chunks) if x['course_id']==course_id]
    scores=ranker._dense(query,ids)
    if not scores: raise ValueError('Dense model returned no similarities')
    result=max(scores.values())
    if not math.isfinite(result):raise ValueError('Dense model returned non-finite scores')
    return float(result)


def calibrate(root: Path, index_path: Path, model_path: Path, out: Path, diagnostics: Path) -> dict:
    # Import lazily to avoid importing heavy libraries in read-only gate checks.
    from .rg08_evaluation import check_index, DATASET_REL
    from .rg08_retriever import Retriever
    root=root.resolve();index_path=index_path.resolve();out=out.resolve();diagnostics=diagnostics.resolve()
    model_path=model_path.resolve()
    if any(x.is_relative_to(root) for x in (out,diagnostics)):
        raise ValueError('Gate files must live OUTSIDE the repository')
    if not model_path.is_dir():raise ValueError('Local E5 model not found; no remote download permitted')
    idx=check_index(root,index_path)
    prompts=_read(root/CALIBRATION_REL)
    pos,neg=_validate_probes(prompts,'calibration')
    holdout=_read(root/HOLDOUT_REL)
    hpos,hneg=_validate_probes(holdout,'holdout')
    benchmark=_read(root/DATASET_REL)
    all_questions={x['question'].casefold().strip() for x in benchmark.get('cases',[])}
    cal={x.casefold().strip() for x in pos+neg}; held={x.casefold().strip() for x in hpos+hneg}
    if cal.intersection(held) or cal.intersection(all_questions) or held.intersection(all_questions):
        raise ValueError('Calibration, holdout and benchmark questions overlap; stop')
    ranker=Retriever(idx['chunks'],embedding_model=str(model_path))
    pos_scores=[_score(ranker,COURSE_ID,q) for q in pos]
    neg_scores=[_score(ranker,COURSE_ID,q) for q in neg]
    low=min(pos_scores);high=max(neg_scores)
    gap=low-high
    threshold=(low+high)/2 if gap>=0.02 else None
    held_pos_scores=[_score(ranker,COURSE_ID,q) for q in hpos]
    held_neg_scores=[_score(ranker,COURSE_ID,q) for q in hneg]
    hold_pos_correct=sum(x>=threshold for x in held_pos_scores) if threshold is not None else 0
    hold_neg_correct=sum(x<threshold for x in held_neg_scores) if threshold is not None else 0
    # Pass only if the independent holdout also separates completely.
    holdout_pass=(threshold is not None and hold_pos_correct==len(hpos)
                  and hold_neg_correct==len(hneg))
    result={
        'schema_version':SCHEMA,'pilot_course_id':COURSE_ID,
        'index_sha256':_sha(index_path),'model_path':str(model_path),
        'evaluated_at_utc':datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'calibration_positive_count':len(pos),'calibration_negative_count':len(neg),
        'calibration_positive_min':low,'calibration_negative_max':high,
        'calibration_gap':gap,'threshold':threshold,
        'holdout_positive_correct':hold_pos_correct,'holdout_positive_count':len(hpos),
        'holdout_negative_correct':hold_neg_correct,'holdout_negative_count':len(hneg),
        'calibration_status':'separated_provisional' if holdout_pass else 'NOT_SEPARABLE_DO_NOT_USE',
        'warning':'Pilot-only provisional score cutoff, not confidence probability or production safety proof. '
                  'False evidence may remain for untested topics; do not enable LLM on this basis alone.',
        'calibration_examples':[{'label':'positive','max_cosine':round(s,5)} for s in pos_scores]+[
                               {'label':'negative','max_cosine':round(s,5)} for s in neg_scores],
        'holdout_examples':[{'label':'positive','max_cosine':round(s,5)} for s in held_pos_scores]+[
                            {'label':'negative','max_cosine':round(s,5)} for s in held_neg_scores],
    }
    diagnostics.parent.mkdir(parents=True,exist_ok=True)
    diagnostics.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    if not holdout_pass:
        if out.is_file():
            # Do not leave an old accepted gate in place after failed recalibration.
            out.unlink()
        print(f'NOT SEPARABLE: calibration gap={gap:.4f}, holdout positives={hold_pos_correct}/{len(hpos)}, '
              f'negatives={hold_neg_correct}/{len(hneg)}. Gate NOT installed.')
        print('DIAGNOSTICS:',diagnostics)
        return result
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'PROVISIONAL GATE READY: threshold={threshold:.4f}, positive min={low:.4f}, negative max={high:.4f}')
    print(f'HOLDOUT: positives={hold_pos_correct}/{len(hpos)}, negatives={hold_neg_correct}/{len(hneg)}')
    print('GATE:',out)
    return result


def main(argv=None) -> int:
    p=argparse.ArgumentParser(description='RG08-04 open-set E5 relevance calibration, local pilot only')
    p.add_argument('operation',choices=['calibrate'])
    p.add_argument('--root',type=Path,default=Path.cwd())
    p.add_argument('--index',type=Path,default=INDEX_REL)
    p.add_argument('--model-path',type=Path,required=True)
    p.add_argument('--out',type=Path,default=GATE_REL)
    p.add_argument('--diagnostics',type=Path,default=DIAG_REL)
    a=p.parse_args(argv)
    root=a.root.resolve()
    try:
        info=calibrate(root,(root/a.index),(root/a.model_path),(root/a.out),(root/a.diagnostics))
        return 0 if info['calibration_status']=='separated_provisional' else 2
    except (OSError,ValueError,KeyError,TypeError,RuntimeError,ImportError) as exc:
        print('STOP:',exc,file=sys.stderr)
        return 1

if __name__=='__main__':raise SystemExit(main())
