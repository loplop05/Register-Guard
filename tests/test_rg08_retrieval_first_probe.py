import json
from unittest.mock import Mock
from types import SimpleNamespace
import pytest
from src.knowledge import rg08_retrieval_first_probe as p

TEXT='The course covers intellectual property and professional ethics. Students discuss privacy and security.'
C={'chunk_id':'0114150-02-x','course_id':'0114150','section_id':'02','text':TEXT,'source_file':'data/knowledge/raw/0114150.pdf','active_pdf_page':1,'active_pdf_sha256':'a'*64,'content_scope':'project_adapted_content'}
INDEX={'schema_version':'rg08_full_index_v1','student_facing':False,'course_profiles':{'0114150':{'status':'candidate_content','candidate_chunk_count':1},'0142490':{'status':'profile_only','profile_context':[{'text':'Limited information'}]}},'chunks':[C]}
DRAFT={'ids':['S1.1']}
REVIEW={'reason':'direct excerpt','accept':True}
def run(responses,question='What does the course cover about intellectual property?',cid='0114150',lang='en',hits=None):
    retriever=Mock();retriever.retrieve.return_value=hits if hits is not None else [SimpleNamespace(course_id='0114150',chunk_id=C['chunk_id'])]
    g=Mock(side_effect=[json.dumps(x,ensure_ascii=False) if isinstance(x,dict) else x for x in responses]);return p.run(INDEX,retriever,cid,question,lang,g),g,retriever

def test_exact_span():
    x,g,r=run([DRAFT,REVIEW]);assert x['status']=='candidate_extractive_review_pending';assert x['claims'][0]['quote']==TEXT.split('. ')[0]+'.';assert x['claims'][0]['text']==x['claims'][0]['quote'];assert not x['answer'] and not x['student_facing'] and not x['semantic_entailment_verified'];assert g.call_count==2

def test_arabic_wrapper_no_translation():
    x,g,_=run([DRAFT,REVIEW],lang='ar');assert x['draft_answer'].startswith('مقتطفات') and x['claims'][0]['quote'] in x['draft_answer']

def test_rejected_review():
    x,g,_=run([DRAFT,{'reason':'missing part','accept':False}]);assert x['status']=='relevance_review_rejected' and not x['draft_answer'] and not x['claims']

def test_abstain():
    x,g,_=run([{'ids':[]}]);assert x['status']=='no_supported_evidence' and g.call_count==1

@pytest.mark.parametrize('bad',[{'ids':['S99.1']},{'ids':'S1.1'},{'ids':[1]},{'ids':['S1.1','S1.1']},{'ids':['S1.1'],'text':'fabrication'}])
def test_invalid_selection(bad):
    x,g,_=run([bad,bad]);assert x['status']=='invalid_generated_evidence' and not x['answer']

def test_retry():
    x,g,_=run([{},DRAFT,REVIEW]);assert x['status']=='candidate_extractive_review_pending' and g.call_count==3

def test_invalid_review():
    x,g,_=run([DRAFT,{},{}]);assert x['status']=='invalid_generated_evidence' and not x['draft_answer']

def test_outage():
    x,g,_=run([TimeoutError('offline')]);assert x['status']=='generation_unavailable' and g.call_count==1

@pytest.mark.parametrize('cid,q,status',[('0114150','Can I register?','core_only'),('0142490','Course content?','profile_only'),('9999999','Course content?','unknown_course'),('0114150','What is the current exam date?','unsupported_logistics')])
def test_routing(cid,q,status):
    x,g,r=run([],cid=cid,question=q);assert x['status']==status;g.assert_not_called();r.retrieve.assert_not_called()

def test_cross_course():
    x,g,_=run([],hits=[SimpleNamespace(course_id='9999999',chunk_id=C['chunk_id'])]);assert x['status']=='retrieval_error';g.assert_not_called()

def test_empty():
    x,g,_=run([],hits=[]);assert x['status']=='no_supported_evidence';g.assert_not_called()

def test_tenth_candidate():
    chunks=[{**C,'chunk_id':f'0114150-02-{i}'} for i in range(1,11)]
    index={**INDEX,'chunks':chunks,'course_profiles':{**INDEX['course_profiles'],'0114150':{'status':'candidate_content','candidate_chunk_count':10}}}
    r=Mock();r.retrieve.return_value=[SimpleNamespace(course_id='0114150',chunk_id=c['chunk_id']) for c in chunks]
    g=Mock(side_effect=[json.dumps({**DRAFT,'ids':['S10.2']}),json.dumps(REVIEW)])
    x=p.run(index,r,'0114150','What is covered?','en',g);assert x['status']=='candidate_extractive_review_pending' and x['claims'][0]['chunk_id']==chunks[-1]['chunk_id'];assert 'S10.2' in g.call_args_list[0].args[0]

def test_all_spans_verbatim():
    for u in p.evidence_units([C]).values():assert u['quote'] in TEXT

def test_source_qualification():
    x,g,_=run([DRAFT,REVIEW]);assert x['claims'][0]['content_scope']=='project_adapted_content'


def test_review_receives_full_source_context():
    x,g,_=run([DRAFT,REVIEW]);assert TEXT in g.call_args_list[1].args[0]
    assert 'source_context' in g.call_args_list[1].args[0]

def test_no_freeform_factual_text_from_model():
    x,g,_=run([DRAFT,{'reason':'Invented extra claim about robotics','accept':True}]);assert 'robotics' not in x['draft_answer'];assert x['claims'][0]['text'] in TEXT


def test_ids_only_schema_and_enum():
    x,g,_=run([DRAFT,REVIEW]); schema=g.call_args_list[0].args[1]
    assert set(schema['properties'])=={'ids'}
    assert schema['properties']['ids']['items']['enum']==['S1.1','S1.2']
    assert x['claims'][0]['source_context']==TEXT

def test_explicit_mixed_abstains_if_second_part_empty():
    x,g,_=run([DRAFT,{'ids':[]}],question='Does the course cover intellectual property and how to repair aircraft engines?')
    assert x['status']=='no_supported_evidence' and not x['claims'] and g.call_count==2
    assert 'how to repair aircraft engines?' in g.call_args_list[1].args[0]

def test_supported_compound_review():
    x,g,_=run([DRAFT,{'ids':['S1.2']},REVIEW,REVIEW,REVIEW],question='What is intellectual property and what about privacy?')
    assert x['status']=='candidate_extractive_review_pending' and len(x['claims'])==2 and g.call_count==5

def test_ordering_preserves_all_units():
    units=p.evidence_units([C]); rows=p.ranked_passages(units,'privacy')
    assert rows[0]['id']=='S1.2' and set(x['id'] for x in rows)==set(units)

def test_arabic_explicit_compound():
    assert len(p.question_parts('هل تغطي المادة الملكية الفكرية وكيف تعمل المحركات؟'))==2

def test_simple_question_not_split():
    assert len(p.question_parts('What does the course cover about research and development?'))==1


def test_arabic_topic_intro_preserves_context():
    q='أنا مهتم بموضوع الأنظمة الخبيرة، هل هو من المحاور المذكورة؟'
    assert p.question_parts(q)==[q]
    x,g,_=run([DRAFT,REVIEW],question=q,lang='ar')
    assert x['status']=='candidate_extractive_review_pending' and g.call_count==2

@pytest.mark.parametrize('label',['Original p. 4','[p. 4]','[L41]','K1','S2, C3'])
def test_bare_locator_not_evidence(label):
    assert not p.evidence_units([{**C,'text':label}])

def test_each_mixed_part_must_pass_review():
    x,g,_=run([DRAFT,DRAFT,REVIEW,{'reason':'unrelated','accept':False}],question='Does the course cover intellectual property and how to repair aircraft engines?')
    assert x['status']=='relevance_review_rejected' and not x['claims'] and not x['answer'] and g.call_count==4
    assert 'source_context' not in g.call_args_list[3].args[0]

def test_review_only_selected_text_supplies_positive_support():
    x,g,_=run([DRAFT,REVIEW])
    assert 'must never supply missing positive support' in g.call_args_list[1].args[0]
