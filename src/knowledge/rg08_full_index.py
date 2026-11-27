"""Rebuild a deterministic internal full-KB index; never a release approval."""
from __future__ import annotations
import argparse, hashlib, json, os, tempfile
from pathlib import Path
from collections import Counter
from . import rg08_project_kb as kb

SCHEMA='rg08_full_index_v1'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2)+'\n').encode('utf-8')

def assemble(report, chunks, provenance):
    rows=report['courses']
    if len(rows)!=61 or report['catalog_total']!=61 or report['problem_counts'] or report['section_boundaries_verified']!=61:
        raise ValueError('Full KB structural gate failed')
    if any(r['status'] not in {'candidate_content','profile_only'} or r['problems'] for r in rows):
        raise ValueError('Blocked or invalid course')
    kb.validate_candidates(rows,chunks)
    counts=Counter(r['status'] for r in rows)
    if counts != {'candidate_content':56,'profile_only':5} or len(chunks)!=report['candidate_chunks']:
        raise ValueError('Unexpected coverage')
    profiles={}
    for r in sorted(rows,key=lambda x:x['course_id']):
        profiles[r['course_id']]={k:r.get(k) for k in ('course_id','course_name_ar','course_name_en','source_class','status','candidate_chunk_count','active_pdf','actual_active_pdf_sha256','active_pdf_page_count','profile_context','warnings','metadata_sha256')}
    return {'schema_version':SCHEMA,'student_facing':False,'provenance':provenance,'course_profiles':profiles,'chunks':sorted(chunks,key=lambda x:(x['course_id'],x['section_id'],x['active_pdf_page'],x['chunk_id']))}

def build(root):
    import pymupdf
    root=Path(root).resolve()
    report,chunks=kb.scan(root,kb.read_json(root/kb.BASELINE))
    inputs=[kb.BASELINE, 'data/knowledge/metadata/rg08_project_kb_sections.json','data/plan/courses.csv','data/plan/prerequisites.csv','data/plan/academic_rules.json','src/knowledge/rg08_project_kb.py','src/knowledge/rg08_kb_sections.py','src/knowledge/rg08_corpus.py','src/knowledge/rg08_full_index.py']
    return assemble(report,chunks,{'pymupdf':pymupdf.VersionBind,'input_sha256':{p:sha(root/p) for p in inputs}})

def route(index,course_id):
    if index.get('schema_version')!=SCHEMA or index.get('student_facing') is not False:
        raise ValueError('Invalid development index')
    if not isinstance(course_id,str) or course_id not in index['course_profiles']:
        return {'status':'unknown_course','chunks':[],'profile_context':[]}
    p=index['course_profiles'][course_id]
    chunks=[c for c in index['chunks'] if c['course_id']==course_id]
    if p['status']=='profile_only':
        if chunks: raise ValueError('Profile content leak')
        return {'status':'profile_only','chunks':[],'profile_context':p['profile_context']}
    if p['status']!='candidate_content' or len(chunks)!=p['candidate_chunk_count'] or not chunks:
        raise ValueError('Invalid educational coverage')
    return {'status':'candidate_content','chunks':chunks,'profile_context':[]}

def check(index):
    counts=Counter()
    seen=set()
    if len(index['course_profiles'])!=61:raise ValueError('Course coverage')
    for cid in index['course_profiles']:
        result=route(index,cid); counts[result['status']]+=1
        for c in result['chunks']:
            if c['chunk_id'] in seen or c['section_id'] not in kb.ALLOWED or c['course_id']!=cid:raise ValueError('Chunk isolation')
            seen.add(c['chunk_id'])
    if len(seen)!=len(index['chunks']) or counts!={'candidate_content':56,'profile_only':5}:raise ValueError('Coverage or orphan chunks')
    if route(index,'9999999')['chunks']:raise ValueError('Unknown course leak')
    return {'courses':61,'educational_courses':56,'limited_profiles':5,'chunks':len(seen),'student_facing':False}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['build','verify']);p.add_argument('--root',type=Path,default=Path.cwd());p.add_argument('--out',type=Path,required=True);p.add_argument('--expected-chunks',type=int)
    a=p.parse_args(); root=a.root.resolve();out=a.out.resolve()
    if root==out or root in out.parents: p.error('Use an output file outside repository')
    index=build(root); summary=check(index); data=encode(index)
    if a.expected_chunks is not None and summary['chunks']!=a.expected_chunks:raise SystemExit('Unexpected chunk count: '+str(summary['chunks']))
    if a.command=='verify':
        if out.read_bytes()!=data:raise SystemExit('Index differs from fresh rebuild')
    else:
        if out.exists():raise SystemExit('Output already exists; use a new path or verify')
        out.parent.mkdir(parents=True,exist_ok=True)
        with out.open('xb') as f:f.write(data)
    print(json.dumps({**summary,'pymupdf':index['provenance']['pymupdf'],'index_sha256':hashlib.sha256(data).hexdigest(),'operation':a.command},indent=2))

if __name__=='__main__':main()
