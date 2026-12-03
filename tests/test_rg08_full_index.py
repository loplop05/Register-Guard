import copy
from pathlib import Path
import pytest
from src.knowledge import rg08_full_index as idx

@pytest.fixture(scope='module')
def built():
    return idx.build(Path(__file__).resolve().parents[1])

def test_coverage(built):
    assert idx.check(built)['courses']==61

def test_rebuild(built):
    assert idx.encode(built)==idx.encode(idx.build(Path(__file__).resolve().parents[1]))

def test_unknown(built):
    for cid in ('9999999','',None,123):
        assert idx.route(built,cid)=={'status':'unknown_course','chunks':[],'profile_context':[]}

def test_all_routes(built):
    for cid,p in built['course_profiles'].items():
        r=idx.route(built,cid)
        assert all(c['course_id']==cid for c in r['chunks'])
        assert bool(r['profile_context'])==(p['status']=='profile_only')

def test_duplicate_rejected(built):
    bad=copy.deepcopy(built);bad['chunks'].append(bad['chunks'][0]);
    with pytest.raises(ValueError):idx.check(bad)

def test_protected_rejected(built):
    bad=copy.deepcopy(built);bad['chunks'][0]['section_id']='05'
    with pytest.raises(ValueError):idx.check(bad)

def test_orphan_rejected(built):
    bad=copy.deepcopy(built);bad['chunks'].append({**bad['chunks'][0],'course_id':'9999999'})
    with pytest.raises(ValueError):idx.check(bad)

def test_release_flag_rejected(built):
    bad=copy.deepcopy(built);bad['student_facing']=True
    with pytest.raises(ValueError):idx.check(bad)

def test_related_course_scope(built):
    r=idx.route(built,'0125220')
    assert all(c['section_id']=='02' and c['content_scope']=='shared_overview_related_source_only' for c in r['chunks'])
