"""Synthetic PDF tests for the project-KB policy, independent of original syllabi."""
import csv
import json
from pathlib import Path
import fitz
import pytest
from src.knowledge import rg08_project_kb as kb
from src.knowledge.rg08_retriever import Retriever

CID = '0114150'
ROW = {'course_id': CID, 'name_ar': 'أخلاقيات المهنة', 'credits': '3', 'category': 'college_required'}
BASE_META = {'canonical_course_id': CID, 'course_name_ar': ROW['name_ar'], 'credit_hours': 3, 'catalog_category': ROW['category'], 'canonical_plan': '2023/2024', 'source': {'source_type': 'project_generated_no_official_source'}}
HEADS = '''01 Identity & source provenance
0114150
02 Course description
Ethical reasoning and privacy in information technology.
03 Learning outcomes
Analyze professional dilemmas using ethical reasoning.
04 Topic progression
01 Introduction to computer ethics and responsibility.
05 Assessment snapshot
SECRET grading rule only in section five.
06 Practical tasks & activities
Analyze case studies in computing ethics.
07 References / learning resources
Ethics in information technology textbook.
08 Core alignment and usage notes
SECRET registration rule only in section eight.'''


def profile(meta=BASE_META):
    return kb.normalize_metadata(meta, ROW, 'a'*64)


def pdf(path, text):
    with fitz.open() as doc:
        page = doc.new_page()
        page.insert_text((30, 40), text, fontsize=10)
        doc.save(str(path))


def fixture(tmp_path, text=HEADS, meta=BASE_META):
    for p in ('data/plan','data/knowledge/metadata','data/knowledge/raw'):
        (tmp_path/p).mkdir(parents=True, exist_ok=True)
    with (tmp_path/'data/plan/courses.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(ROW));w.writeheader();w.writerow(ROW)
    (tmp_path/'data/plan/prerequisites.csv').write_text('course_id,required_course_id\n',encoding='utf-8')
    (tmp_path/f'data/knowledge/metadata/{CID}.json').write_text(json.dumps(meta,ensure_ascii=False),encoding='utf-8')
    p=tmp_path/f'data/knowledge/raw/{CID}.pdf';pdf(p,text)
    return {'active_pdf_sha256':{CID:kb.digest(p.read_bytes())}}


def test_project_generated_has_no_original_gate():
    rec, errors = profile()
    assert errors == [] and rec['source_class']=='project_authored_supplementary'
    assert rec['recorded_original_sha256'] is None
    assert rec['official_university_document'] is False


def test_legacy_aliases_normalize_without_mutation():
    meta = {'course_id':CID,'canonical_course_name_ar':ROW['name_ar'],'course_category':ROW['category'],'credits':3,'canonical_study_plan':'2023/2024'}
    old = dict(meta)
    rec, errors = profile(meta)
    assert errors == [] and rec['course_name_ar']==ROW['name_ar'] and meta==old


def test_conflicting_ids_block():
    assert 'identity_mismatch_course_id' in profile(dict(BASE_META,course_id='0119999'))[1]


def test_conflicting_name_alias_blocks():
    assert 'identity_mismatch_course_name_ar' in profile(dict(BASE_META,canonical_course_name_ar='wrong'))[1]


def test_old_hash_not_rewritten():
    meta = dict(BASE_META,pdf_sha256='b'*64)
    rec, errors = profile(meta)
    assert not errors and rec['historical_active_hashes']['pdf_sha256']=='b'*64
    assert 'historical_active_hash_differs_from_pinned_kb' in rec['warnings']


def test_exact_active_page_citations_and_protected_sections():
    rec,_=profile()
    chunks,_=kb.extract_candidates(rec,[HEADS.split('04 Topic')[0], '04 Topic'+HEADS.split('04 Topic')[1]])
    assert len(chunks)==5 and all(c['section_id'] in kb.ALLOWED for c in chunks)
    assert all('SECRET' not in c['text'] for c in chunks)
    assert all(c['source_pages']==[c['active_pdf_page']] and c['original_source_sha256'] is None for c in chunks)
    assert next(c for c in chunks if c['section_id']=='04')['active_pdf_page']==2


def test_unknown_protected_heading_blocks():
    with pytest.raises(ValueError):
        kb.split_sections([HEADS.replace('05 Assessment snapshot','05 Completely unknown heading')])


def test_out_of_order_heading_blocks():
    with pytest.raises(ValueError):
        kb.split_sections([HEADS.replace('03 Learning outcomes','04 Weekly topics')])


def test_placeholders_and_policy_lines_removed():
    rec,_=profile()
    text=HEADS.replace('Ethical reasoning and privacy in information technology.', 'No official syllabus was provided.\nPrerequisites: 90 credit hours.\nSource: original document.')
    chunks,_=kb.extract_candidates(rec,[text])
    assert not any(c['section_id']=='02' for c in chunks)


def test_scan_actual_pdf_and_candidate_citation(tmp_path):
    pins=fixture(tmp_path)
    report,chunks=kb.scan(tmp_path,pins)
    assert report['status_counts']=={'candidate_content':1}
    assert all(c['source_file']==f'data/knowledge/raw/{CID}.pdf' for c in chunks)
    assert all(c['active_pdf_page']==1 for c in chunks)
    assert all(c['active_pdf_sha256']==pins['active_pdf_sha256'][CID] for c in chunks)
    assert report['student_facing'] is False
    assert Retriever(chunks).retrieve(CID,'privacy',method='bm25')
    assert not Retriever(chunks).retrieve('0119999','privacy',method='bm25')


def test_changed_bytes_block_even_if_metadata_unchanged(tmp_path):
    pins=fixture(tmp_path)
    pins['active_pdf_sha256'][CID]='f'*64
    report,chunks=kb.scan(tmp_path,pins)
    assert not chunks and report['status_counts']=={'blocked':1}
    assert 'active_pdf_changed_since_pinned_inventory' in report['courses'][0]['problems']


def test_wrong_pdf_identity_blocks(tmp_path):
    pins=fixture(tmp_path,HEADS.replace(CID,'0119999'))
    report,chunks=kb.scan(tmp_path,pins)
    assert not chunks and report['status_counts']=={'blocked':1}
    assert 'canonical_id_not_found_in_active_pdf' in report['courses'][0]['problems']


def test_no_educational_text_stays_limited(tmp_path):
    lines = HEADS.splitlines()
    text = '\n'.join(line if kb.NUMBERED.match(line) and line[:2]!='01' or line.startswith('01 Identity') or line==CID else 'Not provided in source' for line in lines)
    pins=fixture(tmp_path,text)
    report,chunks=kb.scan(tmp_path,pins)
    assert not chunks and report['status_counts']=={'limited_no_content':1}


def test_candidate_validation_rejects_wrong_page(tmp_path):
    report,chunks=kb.scan(tmp_path,fixture(tmp_path))
    chunks[0]['active_pdf_page']=99
    with pytest.raises(ValueError):
        kb.validate_candidates(report['courses'],chunks)


def test_inventory_catalog_mismatch_blocks(tmp_path):
    pins=fixture(tmp_path)
    pins['active_pdf_sha256']['0119999']='a'*64
    with pytest.raises(ValueError):
        kb.scan(tmp_path,pins)


def test_batch_61_course_isolation_and_coverage(tmp_path):
    for p in ('data/plan','data/knowledge/metadata','data/knowledge/raw'):
        (tmp_path/p).mkdir(parents=True, exist_ok=True)
    pins = {}
    rows = []
    for n in range(61):
        cid = f'{1000000+n:07d}'
        row = dict(ROW, course_id=cid, name_ar=f'Test course {n}')
        meta = dict(BASE_META, canonical_course_id=cid, course_name_ar=row['name_ar'])
        (tmp_path/f'data/knowledge/metadata/{cid}.json').write_text(json.dumps(meta),encoding='utf-8')
        text = HEADS.replace(CID,cid).replace('Ethical reasoning and privacy in information technology.',f'Synthetic course content identifier topic{cid} for batch testing.')
        path = tmp_path/f'data/knowledge/raw/{cid}.pdf'
        pdf(path,text)
        pins[cid] = kb.digest(path.read_bytes())
        rows.append(row)
    with (tmp_path/'data/plan/courses.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(ROW));w.writeheader();w.writerows(rows)
    (tmp_path/'data/plan/prerequisites.csv').write_text('course_id,required_course_id\n',encoding='utf-8')
    report,chunks=kb.scan(tmp_path,{'active_pdf_sha256':pins})
    assert report['status_counts']=={'candidate_content':61}
    assert len(chunks)==305
    ranker=Retriever(chunks)
    for cid in pins:
        ev=ranker.retrieve(cid,f'topic{cid}',method='bm25')
        assert ev and all(e.course_id==cid for e in ev)
        assert not ranker.retrieve(cid,'topic9999999',method='bm25')
