"""RG08-04: inspect individual CrossEncoder errors without changing retrieval behavior.

NO gate installation, approval, index mutation, Core/Agent/LLM/Git changes.
Holdout and stress are evaluation-only and MUST NOT guide threshold tuning.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

from .rg08_evaluation import DATASET_REL, INDEX_REL, check_index, validate_dataset
from .rg08_reranker_diagnostic import (read, score_pieces, validate_probe_sets, _normal)
from .rg08_relevance_gate import CALIBRATION_REL, HOLDOUT_REL
from .rg08_service import is_core_question

SCHEMA = "rg08_reranker_probe_analysis_v1"
STRESS_REL = Path("data/knowledge/evaluation/rg08_pilot_0114150_stress_v7.json")
OUT_REL = Path("../RG08_Backups/rg08_reranker_probe_analysis_0114150.json")


def validate_stress(stress: dict, already_seen: set[str]) -> list[dict]:
    if stress.get('schema_version') != 'rg08_reranker_stress_v1' or stress.get('pilot_course_id') != '0114150':
        raise ValueError('Unexpected stress dataset schema or pilot course')
    cases=stress.get('cases')
    if not isinstance(cases,list) or len(cases)<8:
        raise ValueError('Need at least 8 independent stress probes')
    ids=set()
    for c in cases:
        if (not isinstance(c,dict) or not isinstance(c.get('id'),str) or not c['id']
            or c['id'] in ids or c.get('language') not in ('ar','en')
            or c.get('expected_status') != 'no_supported_evidence'
            or not isinstance(c.get('question'),str) or not c['question'].strip()):
            raise ValueError('Malformed/duplicated stress probe')
        ids.add(c['id'])
        key=_normal(c['question'])
        if key in already_seen or is_core_question(c['question']):
            raise ValueError('Stress probe duplicates another split or routes to Core')
        already_seen.add(key)
    return cases


def inspect_scores(probes: list[dict], matrices: list[list[float]], chunks: list[dict],
                   cutoff: float) -> dict:
    if len(probes)!=len(matrices) or not chunks:
        raise ValueError('Probe/score count mismatch')
    rows=[]
    counts={x:{'total':0,'passed':0,'false_evidence':0,'false_abstention':0} for x in
            ('cal_positive','cal_negative','holdout_positive','holdout_negative','stress_negative')}
    for p,scores in zip(probes,matrices):
        if len(scores)!=len(chunks) or not all(math.isfinite(x) for x in scores):
            raise ValueError('Score size mismatch or nonfinite scores')
        group=p['group'];correct=p['label']=='positive'
        ranked=sorted(range(len(chunks)),key=lambda i:(-scores[i],chunks[i]['chunk_id']))
        best=scores[ranked[0]]
        accept=best>=cutoff
        count=counts[group];count['total']+=1
        if accept:count['passed']+=1
        if accept and not correct:count['false_evidence']+=1
        if not accept and correct:count['false_abstention']+=1
        top=[{'chunk_id':chunks[i]['chunk_id'],'section_id':chunks[i]['section_id'],
              'source_pages':chunks[i].get('source_pages',[]), 'logit':round(scores[i],5),
              'excerpt':chunks[i]['text'][:180]} for i in ranked[:3]]
        rows.append({'split':group,'label':p['label'],'question':p['question'],
                     'max_logit':round(best,6),'above_calibration_cutoff':accept,
                     'error_type':'FALSE_EVIDENCE' if accept and not correct else
                                  'FALSE_ABSTENTION' if not accept and correct else 'none',
                     'top_evidence':top})
    return {'counts':counts,'cases':rows}


def run(root:Path,index_path:Path,model_path:Path,output:Path,model=None)->dict:
    root=root.resolve();index_path=index_path.resolve();model_path=model_path.resolve();output=output.resolve()
    if output.is_relative_to(root):
        raise ValueError('Output report must be outside the repository')
    if model_path.is_relative_to(root) or not model_path.is_dir():
        raise ValueError('Reranker path must be an existing directory outside the repository')
    if not (model_path/'config.json').is_file():
        raise ValueError('Missing reranker config.json')
    if not ((model_path/'model.safetensors').is_file() or (model_path/'pytorch_model.bin').is_file()):
        raise ValueError('Missing reranker weights')
    index=check_index(root,index_path)
    cal=read(root/CALIBRATION_REL);held=read(root/HOLDOUT_REL)
    benchmark=read(root/DATASET_REL)
    validate_dataset(benchmark,index)
    pos,neg,hpos,hneg=validate_probe_sets(cal,held,benchmark)
    seen={_normal(c['question']) for c in benchmark['cases']}
    for group in (pos,neg,hpos,hneg):seen.update(_normal(q) for q in group)
    stress=validate_stress(read(root/STRESS_REL),seen)
    groups=[('cal_positive','positive',pos),('cal_negative','negative',neg),
            ('holdout_positive','positive',hpos),('holdout_negative','negative',hneg),
            ('stress_negative','negative',[s['question'] for s in stress])]
    probes=[{'group':g,'label':l,'question':q} for g,l,qs in groups for q in qs]
    if model is None:
        from sentence_transformers import CrossEncoder
        model=CrossEncoder(str(model_path),device='cpu')
    matrices=score_pieces(model,[p['question'] for p in probes],index['chunks'])
    n0=len(pos);n1=len(neg)
    # NEVER use heldout/stress scores to choose a cutoff.
    cal_negative_max=max(max(row) for row in matrices[n0:n0+n1])
    cutoff=math.nextafter(cal_negative_max,math.inf)
    details=inspect_scores(probes,matrices,index['chunks'],cutoff)
    rep={'schema_version':SCHEMA,'status':'DIAGNOSTIC_ONLY_NOT_INSTALLED',
         'pilot_course_id':'0114150', 'index_sha256':hashlib.sha256(index_path.read_bytes()).hexdigest(),
         'evaluated_at_utc':datetime.now(timezone.utc).isoformat(timespec='seconds'),
         'calibration_only_zero_fp_cutoff_logit':round(cutoff,6),
         'cutoff_method':'strictly above max(calibration negatives); descriptive, not production-safe',
         'warning':'No absolute or calibrated confidence interpretation. Holdout and stress must NOT be used to tune this cutoff.',
         **details}
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(rep,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('RESULT: DIAGNOSTIC_ONLY_NOT_INSTALLED')
    for split,r in details['counts'].items():
        print(f"{split}: {r['total']} cases | false_evidence={r['false_evidence']} | false_abstention={r['false_abstention']}")
    print('FAILURES:')
    for r in details['cases']:
        if r['error_type']!='none':
            print(f"  {r['split']} | {r['error_type']} | {r['max_logit']:+.4f} | {r['question']}")
    print('REPORT:',output)
    print('No gate, service, index, approval, Core, Agent, LLM, or Git changes.')
    return rep


def main(argv=None)->int:
    parser=argparse.ArgumentParser(description='RG08-04 read-only Reranker probe error audit; NOT a gate')
    parser.add_argument('--root',type=Path,default=Path.cwd())
    parser.add_argument('--index',type=Path,default=INDEX_REL)
    parser.add_argument('--model-path',type=Path,required=True)
    parser.add_argument('--out',type=Path,default=OUT_REL)
    args=parser.parse_args(argv)
    try:
        run(args.root,args.root/args.index,args.root/args.model_path,args.root/args.out)
        return 0
    except (OSError,ValueError,KeyError,TypeError,RuntimeError,ImportError) as e:
        print('STOP:',e,file=sys.stderr)
        return 1

if __name__=='__main__':
    raise SystemExit(main())
