"""RG-08 CLI: audit, fail-closed index, question answering, benchmark."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from .rg08_audit import audit_corpus, write_audit_files
from .rg08_corpus import build_corpus
from .rg08_service import retrieve_syllabus


def main():
    cli=argparse.ArgumentParser(description='RegisterGuard RG-08: source-verified local RAG')
    cli.add_argument('--root',type=Path,default=Path('.'),help='Register-Guard repository root')
    sub=cli.add_subparsers(dest='cmd',required=True)
    p=sub.add_parser('audit');p.add_argument('--out',type=Path,default=None);p.add_argument('--manifest',type=Path,default=None);p.add_argument('--discrepancies',type=Path,default=None)
    p=sub.add_parser('build');p.add_argument('--out',type=Path,default=Path('data/knowledge/index/rg08_index.json'));p.add_argument('--max-words',type=int,default=110)
    p=sub.add_parser('ask');p.add_argument('course_id');p.add_argument('question');p.add_argument('--index',type=Path,default=Path('data/knowledge/index/rg08_index.json'));p.add_argument('--top-k',type=int,default=5);p.add_argument('--method',choices=['bm25','dense','hybrid'],default='bm25');p.add_argument('--embedding-model',default=None);p.add_argument('--ollama',action='store_true')
    p=sub.add_parser('evaluate');p.add_argument('questions',type=Path,help='JSON array of {course_id, question, expected_chunk_id}');p.add_argument('--index',type=Path,default=Path('data/knowledge/index/rg08_index.json'));p.add_argument('--method',choices=['bm25','dense','hybrid'],default='bm25');p.add_argument('--embedding-model',default=None)
    args=cli.parse_args()
    if args.cmd=='audit':
        audit=audit_corpus(args.root)
        print(json.dumps({k:v for k,v in audit.items() if k!='courses'},ensure_ascii=False,indent=2))
        if args.out or args.manifest or args.discrepancies:
            write_audit_files(audit,json_out=args.out,manifest_out=args.manifest,discrepancies_out=args.discrepancies)
            print('Audit files saved; these are review artifacts, not ingestion approval')
    elif args.cmd=='build':
        index=build_corpus(args.root,max_words=args.max_words)
        out=args.root/args.out
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(f"Created local index: {out} | courses={len(index['approved_courses'])} | chunks={len(index['chunks'])}")
        if not index['chunks']:print('SAFE EMPTY INDEX: No courses have human approval + retrieval permission. Never auto-approve.')
    elif args.cmd=='ask':
        result=retrieve_syllabus(args.course_id,args.question,top_k=args.top_k,index_path=args.root/args.index,method=args.method,embedding_model=args.embedding_model,use_ollama=args.ollama)
        print(json.dumps(result,ensure_ascii=False,indent=2))
    else:
        from .rg08_retriever import Retriever
        idx=json.loads((args.root/args.index).read_text(encoding='utf-8'))
        cases=json.loads(args.questions.read_text(encoding='utf-8'))
        ranker=Retriever(idx['chunks'],embedding_model=args.embedding_model)
        correct3=0;correct5=0;reciprocal=0.0;total=len(cases)
        for case in cases:
            res=ranker.retrieve(case['course_id'],case['question'],top_k=5,method=args.method)
            ids=[e.chunk_id for e in res];target=case['expected_chunk_id']
            correct3+=int(target in ids[:3]);correct5+=int(target in ids[:5]);reciprocal+=1/(ids.index(target)+1) if target in ids else 0
        print(json.dumps({'method':args.method,'cases':total,'Hit@3':correct3/total if total else 0,'Recall@5':correct5/total if total else 0,'MRR@5':reciprocal/total if total else 0},indent=2))

if __name__=='__main__':main()
