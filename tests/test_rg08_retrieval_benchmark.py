import json
from pathlib import Path
import pytest
from src.knowledge.rg08_full_index import build
from src.knowledge.rg08_retrieval_benchmark import evaluate, matches
ROOT=Path(__file__).resolve().parents[1]
@pytest.fixture(scope='module')
def corpus():
    return build(ROOT),json.loads((ROOT/'data/knowledge/evaluation/rg08_full_retrieval_cases.json').read_text(encoding='utf-8'))
def test_anchor_normalization():
    assert matches('An INTELLECTUAL property topic','intellectual property')
    assert matches('الإحصاء','الاحصاء')
    assert not matches('stacking','stack')
def test_full_bilingual_coverage(corpus):
    index,cases=corpus
    assert len(cases)==123
    assert len({c['id'] for c in cases})==123
    for cid in index['course_profiles']:
        assert {c['language'] for c in cases if c['course_id']==cid}=={'ar','en'}
def test_bm25_benchmark(corpus):
    index,cases=corpus
    result=evaluate(index,cases)
    assert result['routing_passed']==result['routing_total']==11
    assert result['metrics']['all']['cases']==112
    assert 0<=result['metrics']['all']['hit@5']<=1
    assert all(r['target_ids'] for r in result['rows'] if r['kind']=='topic')
def test_missing_anchor_fails(corpus):
    index,cases=corpus
    bad=[{**next(c for c in cases if c['kind']=='topic'),'anchor':'zzzznotpresentzzzz'}]
    with pytest.raises(ValueError,match='Missing evidence anchor'):evaluate(index,bad)
