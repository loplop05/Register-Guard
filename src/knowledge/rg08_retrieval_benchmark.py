"""Internal bilingual retrieval benchmark, not answerability or release approval."""
import argparse, hashlib, json, time
from pathlib import Path
from .rg08_full_index import check, route
from .rg08_retriever import Retriever, tokenize

def matches(text, anchor):
    return ' '+ ' '.join(tokenize(anchor))+' ' in ' '+' '.join(tokenize(text))+' '

def evaluate(index, cases, method='bm25', model=None, retriever=None):
    check(index)
    if retriever is None:
        retriever=Retriever(index['chunks'], embedding_model=model if method!='bm25' else None)
    rows=[]
    for c in cases:
        cid=c['course_id']; r=route(index,cid)
        row={**c,'method':method}
        if c['kind']=='profile':
            row.update(passed=r['status']=='profile_only' and bool(r['profile_context']) and not r['chunks'], rank=None)
        elif c['kind']=='unknown':
            row.update(passed=r['status']=='unknown_course' and not r['chunks'], rank=None)
        else:
            targets={x['chunk_id'] for x in r['chunks'] if matches(x['text'],c['anchor'])}
            if not targets: raise ValueError('Missing evidence anchor: '+c['id'])
            hits=retriever.retrieve(cid,c['question'],top_k=5,method=method)
            if any(x.course_id!=cid for x in hits):raise ValueError('Cross-course leakage')
            rank=next((i for i,x in enumerate(hits,1) if x.chunk_id in targets),None)
            row.update(rank=rank,passed=rank is not None, target_ids=sorted(targets), retrieved_ids=[x.chunk_id for x in hits])
        rows.append(row)
    metrics={}
    for lang in ('ar','en','all'):
        subset=[r for r in rows if r['kind']=='topic' and (lang=='all' or r['language']==lang)]
        n=len(subset)
        metrics[lang]={'cases':n,**{f'hit@{k}':sum(r['rank'] is not None and r['rank']<=k for r in subset)/n for k in (1,3,5)},'mrr@5':sum(1/r['rank'] if r['rank'] else 0 for r in subset)/n}
    return {'metrics':metrics,'routing_passed':sum(r['passed'] for r in rows if r['kind']!='topic'),'routing_total':sum(r['kind']!='topic' for r in rows),'rows':rows}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--index',type=Path,required=True);p.add_argument('--cases',type=Path,default=Path('data/knowledge/evaluation/rg08_full_retrieval_cases.json'));p.add_argument('--out',type=Path,required=True);p.add_argument('--model');p.add_argument('--expected-sha256');a=p.parse_args()
    data=a.index.read_bytes();digest=hashlib.sha256(data).hexdigest()
    if a.expected_sha256 and digest!=a.expected_sha256:raise SystemExit('Index SHA256 mismatch')
    index=json.loads(data);cases=json.loads(a.cases.read_text(encoding='utf-8'))
    result={'student_facing':False,'index_sha256':digest,'model':a.model,'methods':{}}
    semantic=None
    for method in (('bm25','dense','hybrid') if a.model else ('bm25',)):
        if method!='bm25' and semantic is None:
            start=time.perf_counter();semantic=Retriever(index['chunks'],embedding_model=a.model);result['embedding_setup_seconds']=round(time.perf_counter()-start,3)
        start=time.perf_counter();r=evaluate(index,cases,method,a.model,retriever=semantic if method!='bm25' else None);r['seconds']=round(time.perf_counter()-start,3);result['methods'][method]=r
        print(json.dumps({'method':method,**{k:v for k,v in r.items() if k!='rows'}},ensure_ascii=False,indent=2),flush=True)
        a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()
