"""Provisional E5 open-set gate tests; synthetic data only, no model downloads."""
from __future__ import annotations
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from src.knowledge.rg08_relevance_gate import SCHEMA, load_gate, _validate_probes, _score
from src.knowledge.rg08_retriever import Retriever
from src.knowledge.rg08_service import retrieve_syllabus

CID='0114150'

def sample_chunk(text='professional ethics and software privacy'):
    return dict(chunk_id='x',course_id=CID,section_id='02',text=text,source_file='original.pdf',
                source_pages=[1],source_line_ranges=[],original_source_sha256='a'*64,
                active_pdf_sha256='b'*64,active_pdf_page=1)

class RelevanceGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.index_path=self.root/'index.json'
        self.model_path=self.root/'model';self.model_path.mkdir()
        self.index_path.write_text(json.dumps({'schema_version':'rg08_index_v1',
            'approved_courses':[CID],'chunks':[sample_chunk()]}),encoding='utf-8')
        self.gate_path=self.root/'gate.json'
        self.gate=dict(schema_version=SCHEMA,pilot_course_id=CID,
            index_sha256=hashlib.sha256(self.index_path.read_bytes()).hexdigest(),
            model_path=str(self.model_path.resolve()),calibration_status='separated_provisional',
            threshold=0.75,calibration_positive_min=0.87,calibration_negative_max=0.62,
            calibration_positive_count=12,calibration_negative_count=14)
        self.gate_path.write_text(json.dumps(self.gate),encoding='utf-8')

    def test_valid_gate_is_bound_to_index(self):
        self.assertEqual(load_gate(self.gate_path,index_path=self.index_path,model_path=self.model_path)['threshold'],0.75)

    def test_modified_index_invalidates_gate(self):
        self.index_path.write_text(self.index_path.read_text()+'\n')
        with self.assertRaisesRegex(ValueError,'stale'):
            load_gate(self.gate_path,index_path=self.index_path,model_path=self.model_path)

    def test_wrong_model_path_invalidates_gate(self):
        other=self.root/'other';other.mkdir()
        with self.assertRaisesRegex(ValueError,'wrong-model'):
            load_gate(self.gate_path,index_path=self.index_path,model_path=other)

    def test_threshold_outside_gap_rejected(self):
        self.gate['threshold']=0.59
        self.gate_path.write_text(json.dumps(self.gate))
        with self.assertRaisesRegex(ValueError,'score gap'):
            load_gate(self.gate_path,index_path=self.index_path,model_path=self.model_path)

    def test_insufficient_calibration_rejected(self):
        self.gate['calibration_negative_count']=1
        self.gate_path.write_text(json.dumps(self.gate))
        with self.assertRaisesRegex(ValueError,'Insufficient'):
            load_gate(self.gate_path,index_path=self.index_path,model_path=self.model_path)

    def test_no_gate_service_refuses_unsupported_dense(self):
        r=retrieve_syllabus(CID,'quasar nebula superconductivity astrobiology',
                            index_path=self.index_path,method='dense',embedding_model=str(self.model_path))
        self.assertEqual(r['status'],'no_supported_evidence')
        self.assertEqual(len(r['evidence']),0)

    def test_bad_gate_refuses_without_loading_model(self):
        r=retrieve_syllabus(CID,'What is professional ethics?',index_path=self.index_path,
                            method='dense',embedding_model=str(self.model_path),gate_path=self.root/'missing.json')
        self.assertEqual(r['status'],'no_supported_evidence')

    def test_core_question_preempts_invalid_gate(self):
        r=retrieve_syllabus(CID,'هل بقدر أسجل المادة؟',index_path=self.index_path,
                            method='hybrid',embedding_model=str(self.model_path))
        self.assertEqual(r['status'],'core_only')

    def test_retriever_gate_rejects_unrelated_dense(self):
        r=Retriever([sample_chunk()]);r._model=object()
        r._dense=lambda query,ids:{0:0.44 if 'quasar' in query else 0.9}
        self.assertEqual(r.retrieve(CID,'quasar nebula',method='dense',min_dense_similarity=0.75),[])
        self.assertEqual(len(r.retrieve(CID,'What are ethics?',method='dense',min_dense_similarity=0.75)),1)

    def test_hybrid_gate_checks_semantic_not_rrf_score(self):
        r=Retriever([sample_chunk()]);r._model=object()
        r._dense=lambda query,ids:{0:0.1}
        self.assertEqual(r.retrieve(CID,'professional ethics',method='hybrid',min_dense_similarity=0.75),[])

    def test_probe_duplicate_labels_blocked(self):
        cases={'schema_version':'rg08_gate_probes_v1','pilot_course_id':CID,
               'positive_queries':['same']*8,'negative_queries':['same']*8}
        with self.assertRaisesRegex(ValueError,'overlapping'):
            _validate_probes(cases,'calibration')

    def test_dense_score_must_be_finite(self):
        fake=SimpleNamespace(chunks=[sample_chunk()],_dense=lambda q,ids:{0:float('nan')})
        with self.assertRaisesRegex(ValueError,'non-finite'):
            _score(fake,CID,'any')

if __name__=='__main__':unittest.main()
