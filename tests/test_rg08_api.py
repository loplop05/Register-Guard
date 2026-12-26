import json
import pytest
from src.knowledge import rg08_api as api

@pytest.fixture
def setup(monkeypatch,tmp_path):
    c={'chunk_id':'x','course_id':'0114150','text':'Evidence about ethics.','section_id':'02','active_pdf_sha256':'abc','source_file':'x.pdf','active_pdf_page':1}
    idx={'chunks':[c]}; obj=api.KnowledgeAPI(tmp_path/'index.json')
    monkeypatch.setattr(obj,'_load',lambda:idx)
    monkeypatch.setattr(api,'route',lambda i,cid:{'status':'candidate_content','chunks':[c]} if cid=='0114150' else {'status':'unknown_course'})
    calls=[]
    monkeypatch.setattr(api,'Retriever',lambda *a,**k:calls.append(1) or object())
    raw={'status':'candidate_extractive_review_pending','course_id':'0114150','student_facing':False,'answer':'','draft_answer':'UNTRUSTED','claims':[{'chunk_id':'x','quote':c['text'],'text':c['text'],'source_context':c['text'],'source_file':'fake.pdf'}],'retrieved_ids':['x']}
    monkeypatch.setattr(api.pipeline,'run',lambda *a, **kw:raw)
    return obj,raw,calls

def test_candidate_is_internal(setup):
    o,r,c=setup; v=o.query('0114150','ethics','en'); assert v['status']=='evidence_review_pending' and v['answer']=='' and v['student_facing'] is False and v['review_required']; assert v['evidence'][0]['source_file']=='x.pdf'; assert 'draft_answer' not in v; json.dumps(v); o.query('0114150','ethics','en'); assert len(c)==1
@pytest.mark.parametrize('field,value',[('quote','invented'),('source_context','wrong'),('text','wrong'),('chunk_id','other')])
def test_bad_claim(setup,field,value):
    o,r,_=setup;r['claims'][0][field]=value;v=o.query('0114150','ethics','en');assert v['status']=='retrieval_error' and not v['evidence']
@pytest.mark.parametrize('status,expected',[('no_supported_evidence','no_supported_evidence'),('relevance_review_rejected','no_supported_evidence'),('generation_unavailable','generation_unavailable'),('answered','retrieval_error')])
def test_status(setup,status,expected):
    o,r,_=setup;r['status']=status;v=o.query('0114150','ethics','en');assert v['status']==expected and not v['evidence'] and v['answer']==''
@pytest.mark.parametrize('cid,q,l,s',[('bad','x','en','invalid_course_id'),('0114150','','en','invalid_question'),('0114150','x','fr','invalid_question'),('0114150','Can I register?','en','core_only'),('0114150','What is the current exam date?','en','unsupported_logistics'),('9999999','x','en','unknown_course')])
def test_routes(setup,cid,q,l,s):
    o,r,c=setup; assert o.query(cid,q,l)['status']==s;assert not c

def test_missing_and_invalid(tmp_path):
    p=tmp_path/'index';o=api.KnowledgeAPI(p);assert o.query('0114150','ethics','en')['status']=='no_index';p.write_text('{}');assert o.query('0114150','ethics','en')['status']=='invalid_index'

def test_profile(setup,monkeypatch):
    o,r,c=setup;monkeypatch.setattr(api,'route',lambda *a:{'status':'profile_only','profile_context':[{'text':'limited'}]});v=o.query('0142490','content','en');assert v['status']=='profile_only' and not c and not v['answer']

def test_retrieval_scope(setup):
    o,r,c=setup;r['retrieved_ids'].append('other');assert o.query('0114150','ethics','en')['status']=='retrieval_error'


def test_query_supplies_shared_generators_for_initial_and_recovery_calls(setup, monkeypatch):
    from src import openai_provider

    o, raw, _ = setup
    stages = []

    def fake_generate(prompt, schema, *, stage, **kwargs):
        stages.append(stage)
        return '{"ids":[]}'

    def fake_run(index, retriever, course_id, question, language, *, generate):
        assert json.loads(generate("selection prompt", {"required": ["ids"]})) == {"ids": []}
        return raw

    def fake_recover(root, index, index_sha256, course_id, question, language, initial, *, generate):
        assert json.loads(generate("recovery prompt", {"required": ["ids"]})) == {"ids": []}
        return initial, {"attempted": True, "model_calls": 1}

    monkeypatch.setattr(openai_provider, "generate_structured_json", fake_generate)
    monkeypatch.setattr(api.pipeline, "run", fake_run)
    monkeypatch.setattr(api.pipeline, "recover_overview", fake_recover)

    result = o.query("0114150", "ethics", "en")

    assert result["status"] == "evidence_review_pending"
    assert stages == [
        openai_provider.Stage.EVIDENCE_SELECTION,
        openai_provider.Stage.OVERVIEW_RECOVERY,
    ]


def test_luna_generation_failure_maps_to_pinned_safe_status(setup, monkeypatch):
    from src import openai_provider

    o, _raw, _ = setup

    def missing_key(*_args, **_kwargs):
        raise openai_provider.MissingCredentialsError("synthetic missing key")

    def fake_run(index, retriever, course_id, question, language, *, generate):
        try:
            generate("synthetic prompt", {"required": ["ids"]})
        except TimeoutError:
            return {"status": "generation_unavailable"}
        raise AssertionError("The missing-credential fallback must be used")

    monkeypatch.setattr(openai_provider, "generate_structured_json", missing_key)
    monkeypatch.setattr(api.pipeline, "run", fake_run)

    result = o.query("0114150", "ethics", "en")

    assert result["status"] == "generation_unavailable"
    assert result["answer"] == ""
    assert result["evidence"] == []
