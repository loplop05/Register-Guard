"""Arabic/English BM25 and optional multilingual dense + RRF hybrid retrieval."""
from __future__ import annotations
import math
import re
import unicodedata
from collections import Counter
from functools import lru_cache
from .rg08_models import Evidence

_TRANSLATE = str.maketrans('٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹','01234567890123456789')
_DIACRITICS=re.compile(r'[\u064b-\u065f\u0670\u06d6-\u06ed\u0640]')
_WORD=re.compile(r'[^\W_]+',re.UNICODE)


def tokenize(text:str)->list[str]:
    text=unicodedata.normalize('NFKC',text).translate(_TRANSLATE).casefold()
    text=_DIACRITICS.sub('',text)
    text=re.sub('[أإآٱ]','ا',text).replace('ى','ي')
    return _WORD.findall(text)


class Retriever:
    def __init__(self,chunks:list[dict],*,embedding_model:str|None=None):
        self.chunks=chunks
        self.tokens=[tokenize(c['text']) for c in chunks]
        self.freqs=[Counter(x) for x in self.tokens]
        self.avglen=sum(map(len,self.tokens))/max(1,len(chunks))
        self.df=Counter()
        for t in self.tokens:self.df.update(set(t))
        self.embedding_model=embedding_model
        self._model=None;self._embeddings=None
        if embedding_model and chunks:
            try:
                from sentence_transformers import SentenceTransformer
                import numpy as np
                self._model=SentenceTransformer(embedding_model)
                self._embeddings=np.asarray(self._model.encode(['passage: '+c['text'] for c in chunks],normalize_embeddings=True,show_progress_bar=False))
            except ImportError as exc:
                raise RuntimeError('Install sentence-transformers for optional dense retrieval') from exc

    def _bm25(self,query:str,ids:list[int])->dict[int,float]:
        q=tokenize(query)
        scores={}
        # IDF scoped to current course ID; prevents cross-course leakage.
        n=len(ids)
        df=Counter()
        for i in ids:df.update(set(self.tokens[i]))
        avglen=sum(len(self.tokens[i]) for i in ids)/max(1,n)
        for i in ids:
            score=0.0;length=len(self.tokens[i])
            for word in set(q):
                f=self.freqs[i][word]
                if not f:continue
                idf=math.log(1 + (n-df[word]+0.5)/(df[word]+0.5))
                score+=idf*f*2.2/(f+1.2*(0.25+0.75*length/max(1,avglen)))
            if score>0:scores[i]=score
        return scores

    def _dense(self,query:str,ids:list[int])->dict[int,float]:
        if self._model is None:return {}
        import numpy as np
        q=self._model.encode(['query: '+query],normalize_embeddings=True)[0]
        return {i:float(np.dot(q,self._embeddings[i])) for i in ids}

    def retrieve(self,course_id:str,question:str,top_k:int=5,method:str='hybrid',*,min_dense_similarity:float|None=None)->list[Evidence]:
        if not re.fullmatch(r'\d{7}',course_id):raise ValueError('course_id must be canonical 7 digits')
        if not question.strip():return []
        ids=[i for i,c in enumerate(self.chunks) if c['course_id']==course_id]
        if not ids:return []
        lexical=self._bm25(question,ids)
        dense=self._dense(question,ids) if method in ('hybrid','dense') else {}
        if method=='dense' and self._model is None:
            raise RuntimeError('Dense embedding model not configured')
        if method not in ('bm25','dense','hybrid'):
            raise ValueError('method must be bm25, dense, or hybrid')
        # Open-set guard. The similarity cutoff must be locally calibrated;
        # RRF scores are ranking-only and cannot be used as confidence.
        if method in ('dense','hybrid') and min_dense_similarity is not None:
            if not dense or max(dense.values()) < min_dense_similarity:
                return []
        # RRF only when both channels available. No zero-evidence fallback.
        if dense and method=='hybrid':
            a=sorted(lexical,key=lexical.get,reverse=True)
            b=sorted(dense,key=dense.get,reverse=True)
            fused={}
            for ranked in (a,b):
                for pos,i in enumerate(ranked,1):fused[i]=fused.get(i,0)+1/(60+pos)
            rank=sorted(fused,key=lambda i:fused[i],reverse=True)
            scores=fused
        else:
            scores=dense if method=='dense' else lexical
            rank=sorted(scores,key=lambda i:scores[i],reverse=True)
        return [Evidence(**{k:self.chunks[i].get(k) for k in Evidence.__dataclass_fields__ if k!='score'},score=float(scores[i])) for i in rank[:top_k]]
