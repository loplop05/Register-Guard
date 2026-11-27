import json
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from src.knowledge import rg08_full_generation_probe as p

C={'chunk_id':'0114150-02-x','course_id':'0114150','section_id':'02','text':'The course covers intellectual property and privacy.','source_file':'data/knowledge/raw/0114150.pdf','active_pdf_page':1,'active_pdf_sha256':'a'*64,'source_class':'university_source_adaptation','citation_kind':'active_project_pdf_page'}
INDEX={'schema_version':'rg08_full_index_v1','student_facing':False,'course_profiles':{'0114150':{'status':'candidate_content','candidate_chunk_count':1},'0142490':{'status':'profile_only','profile_context':[{'text':'Limited information','active_pdf_page':1}]}},'chunks':[C]}

def ranker():
    r=Mock();r.retrieve.return_value=[SimpleNamespace(course_id=C['course_id'],chunk_id=C['chunk_id'])];return r

def response(source='S1',quote='intellectual property and privacy',text='The course covers intellectual property.'):
    return json.dumps({'status':'candidate','claims':[{'source':source,'quote':quote,'text':text}]})

def run(r=None,g=None,cid='0114150',q='What is covered?',lang='en'):
    return p.probe(INDEX,r or ranker(),cid,q,lang,g or Mock(return_value=response()))

def test_candidate_is_not_released():
    r=ranker();g=Mock(return_value=response());x=run(r,g)
    assert x['status']=='candidate_needs_semantic_review' and not x['student_facing'] and not x['semantic_entailment_verified'] and x['answer']==''
    assert x['claims'][0]['active_pdf_page']==1
    r.retrieve.assert_called_once_with('0114150','What is covered?',top_k=10,method='hybrid')
    assert 'Answer language: English' in g.call_args.args[0]

@pytest.mark.parametrize('raw',[response('S2'),response(quote='not in source at all'),response(quote='privacy'),'{bad',json.dumps({'status':'candidate','claims':[]}),json.dumps({'status':'insufficient','claims':[{}]})])
def test_bad_evidence(raw):
    assert run(g=Mock(return_value=raw))['status']=='invalid_generated_evidence'

@pytest.mark.parametrize('cid,q,expected',[('0114150','Can I register?','core_only'),('0142490','شو شروط التدريب؟','core_only'),('0114150','What is the current exam date?','unsupported_logistics'),('0142490','Course content?','profile_only'),('9999999','Course content?','unknown_course')])
def test_route_without_generation(cid,q,expected):
    r=ranker();g=Mock();assert run(r,g,cid,q)['status']==expected;r.retrieve.assert_not_called();g.assert_not_called()

def test_cross_course():
    r=ranker();r.retrieve.return_value=[SimpleNamespace(course_id='9999999',chunk_id=C['chunk_id'])];g=Mock();assert run(r,g)['status']=='retrieval_error';g.assert_not_called()

def test_outage():
    assert run(g=Mock(side_effect=TimeoutError('offline')))['status']=='generation_unavailable'

def test_abstain():
    assert run(g=Mock(return_value='{"status":"insufficient","claims":[]}'))['status']=='no_supported_evidence'

def test_arabic_prompt_and_quote():
    g=Mock(return_value=response(text='المادة تغطي الملكية الفكرية.'));x=run(g=g,q='شو بتغطي؟',lang='ar');assert x['status']=='candidate_needs_semantic_review' and 'Answer language: Arabic' in g.call_args.args[0]

def test_semantic_review_is_not_simulated():
    x=run(g=Mock(return_value=response(text='The course teaches aircraft maintenance.')));assert x['status']=='candidate_needs_semantic_review' and not x['semantic_entailment_verified'] and not x['answer']

def test_empty_retrieval():
    r=ranker();r.retrieve.return_value=[];g=Mock();assert run(r,g)['status']=='no_supported_evidence';g.assert_not_called()


def test_repair_invalid_structure():
    g=Mock(side_effect=['{"question":"echo"}',response()]);x=run(g=g)
    assert x['status']=='candidate_needs_semantic_review' and g.call_count==2
    assert x['attempt_failures'][0]['status']=='invalid_generated_evidence'

def test_repair_bounded():
    g=Mock(return_value='{}');x=run(g=g)
    assert x['status']=='invalid_generated_evidence' and g.call_count==2

def test_length_diagnostics(monkeypatch):
    monkeypatch.setattr(p.time,'sleep',lambda _:None)
    g=Mock(side_effect=[p.GenerationFailure('length',{'done_reason':'length'}),response()]);x=run(g=g)
    assert x['status']=='candidate_needs_semantic_review' and x['attempt_failures'][0]['diagnostics']['done_reason']=='length'

def test_500_diagnostics(monkeypatch):
    monkeypatch.setattr(p.time,'sleep',lambda _:None)
    g=Mock(side_effect=p.GenerationFailure('HTTP 500',{'http_status':500,'error_body':'runner error'}));x=run(g=g)
    assert g.call_count==2 and x['diagnostics']['error_body']=='runner error'

def test_schema_sent(monkeypatch):
    import io
    from contextlib import nullcontext
    opener=Mock();opener.open.return_value=nullcontext(io.StringIO(json.dumps({'done':True,'done_reason':'stop','response':response()})))
    monkeypatch.setattr(p.urllib.request,'build_opener',lambda *a:opener)
    assert p.ollama('test')==response()
    body=json.loads(opener.open.call_args.args[0].data)
    assert body['format']==p.RESPONSE_SCHEMA and body['think'] is False
