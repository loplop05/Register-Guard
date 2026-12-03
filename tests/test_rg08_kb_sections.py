"""Regression tests for exact anchors and profile-only boundaries."""
from copy import deepcopy
import pytest
from src.knowledge import rg08_project_kb as kb
from src.knowledge.rg08_kb_sections import split_mapped_sections, layout_line

HASH = 'a' * 64
TITLES = [('01', '01 Identity and source provenance'), ('02', '02\nCourse description وصف المادة'),
          ('03', 'Learning outcomes مخرجات التعلم'), ('04', '04 Weekly topics'),
          ('05', '05 Assessment snapshot'), ('06', '06 Practical tasks'),
          ('07', '07 Learning resources'), ('08', '08 Core alignment')]
BODY = {'01':'SECRET IDENTITY', '02':'Course studies language understanding and practical communication skills.',
        '03':'Learners compare educational concepts using practical examples.', '04':'Week 1 covers essential computational and language concepts.',
        '05':'SECRET ASSESSMENT', '06':'Practice analyzing practical examples and communicating the results.',
        '07':'An introductory textbook on language and communication skills.', '08':'SECRET CORE'}


def sample():
    blocks = [f'{title}\n{BODY[sid]}\n' for sid,title in TITLES]
    return [''.join(blocks)], {'active_pdf_sha256': HASH, 'boundaries': [
        {'section_id': sid, 'page': 1, 'marker_lines': title.splitlines()} for sid,title in TITLES]}, [blocks]


def record(cid='0114150', source_class='university_source_adaptation', original=None):
    return {'course_id':cid, 'source_class':source_class, 'active_pdf':f'data/knowledge/raw/{cid}.pdf',
            'pinned_active_pdf_sha256':HASH, 'recorded_original_course_id':original}


def test_split_numbered_bilingual_and_unnumbered_anchors():
    pages, entry, blocks = sample()
    sections=split_mapped_sections(pages, entry, HASH, page_blocks=blocks)
    assert set(sections)==set(BODY)
    assert all(sections[sid]==[(1,body)] for sid,body in BODY.items())


def test_changed_map_hash_fails_closed():
    pages, entry, blocks = sample()
    with pytest.raises(ValueError, match='digest_mismatch'):
        split_mapped_sections(pages, entry, 'b'*64, page_blocks=blocks)


def test_missing_protected_anchor_fails_closed():
    pages, entry, _ = sample()
    pages[0]=pages[0].replace('05 Assessment snapshot','Unknown title')
    with pytest.raises(ValueError,match='section_anchor_not_unique'):
        split_mapped_sections(pages,entry,HASH)


def test_duplicate_anchor_fails_closed():
    pages, entry, _ = sample()
    pages[0]+='05 Assessment snapshot\n'
    with pytest.raises(ValueError,match='matches_2'):
        split_mapped_sections(pages,entry,HASH)


def test_protected_sections_cannot_be_omitted():
    pages, entry, _=sample()
    entry['omitted_semantic_sections']=['05']
    entry['boundaries']=[x for x in entry['boundaries'] if x['section_id']!='05']
    with pytest.raises(ValueError,match='sequence_failure'):
        split_mapped_sections(pages,entry,HASH)


def test_semantic_remap_of_mixed_assessment_section():
    pages,entry,_=sample()
    entry['omitted_semantic_sections']=['06']
    entry['boundaries']=[x for x in entry['boundaries'] if x['section_id']!='06']
    sections=split_mapped_sections(pages,entry,HASH)
    assert not sections['06'] and any(BODY['06'] in s for _,s in sections['05'])


def test_mapped_chunks_never_cross_protected_sections():
    pages,entry,blocks=sample()
    chunks,_=kb.extract_candidates(record(),pages,section_map=entry,page_blocks=blocks)
    assert len(chunks)==5 and all(c['section_id'] in kb.ALLOWED and 'SECRET' not in c['text'] for c in chunks)
    assert all(c['text'] in ' '.join(pages[0].split()) and c['active_pdf_page']==1 for c in chunks)


def test_repeated_heading_does_not_stitch_disjoint_source_spans():
    pages,entry,blocks=sample()
    text='03A Additional outcomes\nApply these ideas to illustrative course exercises.\n'
    blocks[0].insert(3,text)
    pages[0]=''.join(blocks[0])
    entry['boundaries'].insert(3,{'section_id':'03','page':1,'marker_lines':['03A Additional outcomes']})
    chunks,_=kb.extract_candidates(record(),pages,section_map=entry,page_blocks=blocks)
    outcome=[c['text'] for c in chunks if c['section_id']=='03']
    assert len(outcome)==2
    assert all(t in ' '.join(pages[0].split()) for t in outcome)


def test_whole_block_exclusion_does_not_stitch_protected_text():
    pages,entry,blocks=sample()
    blocks[0].insert(2,'Prerequisite: 90 credit hours.\nSECRET MUST NOT LEAK.\n')
    blocks[0].insert(3,'Learners explore several important models of communication.\n')
    pages[0]=''.join(blocks[0])
    chunks,_=kb.extract_candidates(record(),pages,section_map=entry,page_blocks=blocks)
    assert all('SECRET' not in c['text'] for c in chunks)
    assert sum(c['section_id']=='02' for c in chunks)==2


def test_related_course_only_shared_overview():
    pages,entry,blocks=sample()
    chunks,_=kb.extract_candidates(record('0125220','related_course_adaptation_unverified','0133232'),pages,section_map=entry,page_blocks=blocks)
    assert len(chunks)==1 and chunks[0]['section_id']=='02'
    assert chunks[0]['content_scope']=='shared_overview_related_source_only'


@pytest.mark.parametrize('cid,kind',[('0142451','project_authored_supplementary'),('0142492','limited_catalog_profile')])
def test_limited_profile_context_separate_from_educational_chunks(cid,kind):
    pages,entry,blocks=sample()
    chunks,details=kb.extract_candidates(record(cid,kind),pages,section_map=entry,page_blocks=blocks)
    assert chunks==[] and details['profile_only']
    assert details['profile_context'][0]['text']==BODY['02']
    assert details['profile_context'][0]['answer_scope']=='content_availability_only'


def test_provenance_class_retained_on_project_generated_chunks():
    pages,entry,blocks=sample()
    chunks,_=kb.extract_candidates(record('0142450','project_authored_supplementary'),pages,section_map=entry,page_blocks=blocks)
    assert all(c['content_scope']=='project_authored_supplementary' and c['official_university_document'] is False for c in chunks)


def test_decorative_layout_footer():
    assert layout_line('R E G I S T E R G U A R D · R G - 0 8')
    assert layout_line('Page 1')
    assert not layout_line('Computer science introduces the study of data and algorithms.')
