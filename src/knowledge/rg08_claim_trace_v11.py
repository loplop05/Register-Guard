"""RG08 v11: inspect RAW claim judge verdicts from v10, read-only diagnostic.

Never use as a runtime safety gate. Does not change v9/v10, index, approvals,
Core, Agent or git state. Existing inspected question sets are NOT blind tests.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from . import rg08_claim_coverage_diagnostic as v10
from . import rg08_answerability_diagnostic as v9

PILOT = '0114150'
FRESH_SCHEMA = 'rg08_claim_coverage_diagnostic_v1'
DEFAULT_FRESH = Path('../RG08_Backups/rg08_claim_coverage_v10_fresh.json')
DEFAULT_OUT_AUDIT = Path('../RG08_Backups/rg08_claim_trace_v11_audit.json')
DEFAULT_OUT_FRESH = Path('../RG08_Backups/rg08_claim_trace_v11_fresh.json')


def _allowed_quote(quote: str, source_pages: list, index: dict) -> bool:
    if not isinstance(quote, str) or not quote.strip() or not isinstance(source_pages, list):
        return False
    for chunk in index.get('chunks', []):
        if (chunk.get('course_id') == PILOT
            and chunk.get('section_id') in v9.ALLOWED
            and chunk.get('source_pages') == source_pages
            and quote in chunk.get('text', '')[:v9.MAX_PASSAGE_LENGTH]):
            return True
    return False


def extract_audit(v9_report: dict) -> list[dict]:
    rows=[]
    for row in v9_report['cases']:
        prior=row.get('outcome', {})
        if prior.get('decision')!='candidate_supported_needs_human_review':
            continue
        rows.append({'case_id':row.get('id', row.get('question', '')[:36]),
                     'split':row.get('split'), 'label':row['label'],
                     'question':row['question'], 'quote':prior['exact_quote'],
                     'section_id':prior['section_id'],
                     'source_pages':prior['source_pages']})
    return rows


def extract_fresh(fresh_report: dict, index: dict) -> list[dict]:
    rows=[]
    for row in fresh_report.get('cases', []):
        if row.get('v9_decision')!='candidate_supported_needs_human_review':
            continue
        quote=row.get('quote')
        pages=row.get('source_pages')
        if not _allowed_quote(quote, pages, index):
            raise ValueError('Fresh quote is not in an approved index chunk; STOP')
        rows.append({'case_id':row['id'], 'split':'fresh', 'label':row['label'],
                     'question':row['question'], 'quote':quote,
                     'source_pages':pages})
    return rows


def inspect(rows: list[dict], critic: Callable[[str,str],dict]) -> dict:
    cases=[]
    for row in rows:
        try:
            raw=critic(row['question'], row['quote'])
            if not isinstance(raw, dict):
                raise ValueError('Judge did not return JSON object')
            decision=v10.validate_claim(raw, row['quote'])
            trace={'verdict':raw.get('verdict'),
                   'missing_aspects':raw.get('missing_aspects'),
                   'supporting_span':raw.get('supporting_span'),
                   'supporting_span_in_quote':isinstance(raw.get('supporting_span'),str)
                       and bool(raw.get('supporting_span'))
                       and raw['supporting_span'] in row['quote'],
                   'validated_decision':decision['decision'],
                   'validated_reason':decision['reason']}
        except (TimeoutError, OSError, ValueError, TypeError, KeyError, json.JSONDecodeError) as e:
            trace={'verdict':'MODEL_ERROR','missing_aspects':[],
                   'supporting_span':'','supporting_span_in_quote':False,
                   'validated_decision':'abstained',
                   'validated_reason':'critic_unavailable_or_invalid',
                   'error_type':type(e).__name__}
        cases.append({**row, **trace})
    counts=Counter((c['label'],str(c['verdict']),c['validated_reason']) for c in cases)
    summary={'tested_candidates':len(cases),
             'positive_candidates':sum(c['label']=='positive' for c in cases),
             'negative_candidates':sum(c['label']=='negative' for c in cases),
             'accepted_positives':sum(c['label']=='positive' and c['validated_decision']!='abstained' for c in cases),
             'accepted_negatives':sum(c['label']=='negative' and c['validated_decision']!='abstained' for c in cases),
             'model_errors':sum(c['verdict']=='MODEL_ERROR' for c in cases),
             'decision_breakdown':[{'label':k[0],'raw_verdict':k[1],'reason':k[2],'count':count}
                                   for k,count in sorted(counts.items())]}
    return {'summary':summary,'cases':cases}


def run(argv=None) -> int:
    ap=argparse.ArgumentParser(description='RG08 raw v10 critic trace (read-only, not a gate)')
    ap.add_argument('--mode',choices=('audit','fresh'),default='audit')
    ap.add_argument('--root',type=Path,default=Path.cwd())
    ap.add_argument('--index',type=Path,default=v10.DEFAULT_INDEX)
    ap.add_argument('--v9-report',type=Path,default=v10.DEFAULT_V9)
    ap.add_argument('--fresh-report',type=Path,default=DEFAULT_FRESH)
    ap.add_argument('--model',default='qwen3:4b')
    ap.add_argument('--limit',type=int,default=0,help='0 = all; >0 = sampling only (incomplete)')
    ap.add_argument('--out',type=Path,default=None)
    args=ap.parse_args(argv)
    try:
        if args.limit<0: raise ValueError('--limit must be >= 0')
        root=args.root.resolve()
        resolve=lambda p:(root/p).resolve()
        out=resolve(args.out or (DEFAULT_OUT_AUDIT if args.mode=='audit' else DEFAULT_OUT_FRESH))
        index_path=resolve(args.index)
        index=v10._index_checked(root,index_path,out)
        v9_path=resolve(args.v9_report)
        original=v10._checked_v9(root,index_path,out,v9_path,index)
        if args.mode=='audit':
            rows=extract_audit(original)
            input_path=v9_path
        else:
            fresh_path=resolve(args.fresh_report)
            if (fresh_path.is_relative_to(root) or fresh_path==out or fresh_path==index_path):
                raise ValueError('Fresh report must be outside repo and different from outputs')
            fresh=v10._load(fresh_path)
            challenge=resolve(v10.DEFAULT_CHALLENGE)
            if (fresh.get('schema_version')!=FRESH_SCHEMA or fresh.get('status')!='DIAGNOSTIC_ONLY_NOT_INSTALLED'
                or fresh.get('mode')!='fresh' or fresh.get('pilot_course_id')!=PILOT
                or fresh.get('index_sha256')!=v9.sha(index_path)
                or fresh.get('input_sha256')!=v9.sha(challenge)):
                raise ValueError('Stale or mismatched fresh report; STOP')
            rows=extract_fresh(fresh,index)
            input_path=fresh_path
        if not rows:raise ValueError('No v9-supported quotes to inspect')
        total=len(rows)
        if args.limit: rows=rows[:args.limit]
        v9.check_ollama_ready(args.model)
        result=inspect(rows,lambda q,qt:v10.judge_claim(q,qt,model=args.model))
        status='DIAGNOSTIC_ONLY' if len(rows)==total else 'INCOMPLETE_SAMPLE'
        if result['summary']['model_errors']:status='INCOMPLETE_MODEL_ERRORS'
        doc={'schema_version':'rg08_claim_trace_v11','status':status,
             'pilot_course_id':PILOT,'mode':args.mode,'model':args.model,
             'evaluated_at_utc':datetime.now(timezone.utc).isoformat(timespec='seconds'),
             'input_report_sha256':v9.sha(input_path),'index_sha256':v9.sha(index_path),
             'total_available_candidates':total,
             'limitations':['Same Qwen model as v9/v10; not independent validation',
                'Raw verdict inspection on known cases only; not a blind evaluation',
                'No safety gate, automatic approval, student-facing answer or changes to source'],
             **result}
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print('STATUS:',status)
        print('SUMMARY:',json.dumps(result['summary'],ensure_ascii=False))
        print('REPORT:',out)
        print('READ ONLY: no Core/Agent/metadata/index changes, no Git actions')
        return 0 if status!='INCOMPLETE_MODEL_ERRORS' else 1
    except (ValueError, TypeError, KeyError, OSError, json.JSONDecodeError, ImportError, RuntimeError) as exc:
        print('STOP:',str(exc),file=sys.stderr)
        return 1


if __name__=='__main__':
    raise SystemExit(run())
