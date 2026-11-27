"""RG08-04 tests: local fixture source and fail-closed index (no Git writes)."""
from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from tests import test_rg08_pilot_approval as fixture
from src.knowledge.rg08_corpus import _is_layout_artifact, build_corpus
from src.knowledge.rg08_evaluation import (
    check_index, validate_dataset, run_evaluation, evaluate_one_method, INDEX_REL, DATASET_REL,
)
from src.knowledge.rg08_service import is_core_question, retrieve_syllabus
from src.knowledge import rg08_pilot_approval as pilot


@unittest.skipUnless(fixture.REAL_PDF.is_file(), 'Pilot source PDF not present')
class RetrievalEvaluationTests(unittest.TestCase):
    git_reader = fixture.PilotApprovalTests.git_reader

    def setUp(self):
        # Reuses isolated metadata/PDF fixture, including Git reader mocked to
        # simulate the pinned commit. Never writes to user's real repository.
        fixture.PilotApprovalTests.setUp(self)
        pilot.approve(self.root,'Evaluation fixture reviewer',None)
        pilot.build(self.root,None)
        self.index_path=self.root.parent/'RG08_Backups'/pilot.INDEX_NAME
        self.dataset_path=Path(__file__).resolve().parents[1]/DATASET_REL
        self.index=json.loads(self.index_path.read_text(encoding='utf-8'))

    def test_manifest_and_index_are_approved_and_scoped(self):
        idx=check_index(self.root,self.index_path)
        self.assertEqual(idx['approved_courses'],[pilot.COURSE_ID])
        self.assertEqual(set(x['section_id'] for x in idx['chunks']),pilot.ALLOWED)
        self.assertFalse(any(_is_layout_artifact(c['text']) for c in idx['chunks']))
        self.assertNotIn('REGISTERGUARD / RG-08 /', ' '.join(x['text'] for x in idx['chunks']))

    def test_real_labelled_benchmark_runs_with_safety(self):
        report=run_evaluation(self.root,self.index_path,self.dataset_path,methods=['bm25'])
        self.assertEqual(report['status'],'benchmark_complete_not_final_acceptance')
        self.assertEqual(report['dataset_cases'],18)
        scored=report['results'][0]
        self.assertEqual(scored['ranking_by_language']['en']['count'],9)
        self.assertEqual(scored['ranking_by_language']['ar']['count'],5)
        self.assertEqual(scored['routing_and_abstention']['correct'],4)
        self.assertEqual(scored['routing_and_abstention']['total'],4)
        self.assertLess(scored['ranking_by_language']['ar']['Hit@3'],1.0)

    def test_full_guard_against_legacy_footer_leak(self):
        d=copy.deepcopy(self.index)
        d['chunks'][0]['text']+=' REGISTERGUARD / RG-08 / 0114150 Unofficial project adaptation | 1 / 3'
        self.index_path.write_text(json.dumps(d),encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'Layout footer still indexed'):
            check_index(self.root,self.index_path)

    def test_source_provenance_tampering_refuses(self):
        d=copy.deepcopy(self.index)
        d['chunks'][0]['original_source_sha256']='0'*64
        self.index_path.write_text(json.dumps(d),encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'provenance-invalid'):
            check_index(self.root,self.index_path)

    def test_page_out_of_range_refuses(self):
        d=copy.deepcopy(self.index)
        d['chunks'][0]['source_pages']=[6]
        self.index_path.write_text(json.dumps(d),encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'Invalid original source pages'):
            check_index(self.root,self.index_path)

    def test_approval_flag_revocation_refuses(self):
        meta=json.loads(self.meta_path.read_text(encoding='utf-8'))
        meta['ingestion_approved']=False
        self.meta_path.write_text(json.dumps(meta),encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'not approved'):
            check_index(self.root,self.index_path)

    def test_unapproved_course_never_searched(self):
        d=json.loads(self.index_path.read_text(encoding='utf-8'))
        result=retrieve_syllabus('0142453','What topics are taught?',index_path=self.index_path)
        self.assertEqual(result['status'],'no_approved_source')
        self.assertEqual(d['approved_courses'],[pilot.COURSE_ID])

    def test_colloquial_arabic_core_routing(self):
        questions=[
            'هل بقدر أسجل المادة إذا ما خلصت المتطلب السابق؟',
            'هل بقدر اسجل المساق؟','ما هي المتطلبات السابقة للمادة؟',
            'هل يمكنني أسجل المادة؟','Can I take this course?',
        ]
        for q in questions:
            with self.subTest(q=q):
                self.assertTrue(is_core_question(q))
                self.assertEqual(retrieve_syllabus(pilot.COURSE_ID,q,index_path=self.index_path)['status'],'core_only')
        self.assertFalse(is_core_question('شو المواضيع اللي بدرسها المساق؟'))

    def test_dataset_rejects_bad_relevance_labels(self):
        dataset=json.loads(self.dataset_path.read_text(encoding='utf-8'))
        dataset['cases'][0]['expected_sections']=['08']
        with self.assertRaisesRegex(ValueError,'valid section labels'):
            validate_dataset(dataset,self.index)

    def test_dataset_rejects_duplicate_ids(self):
        dataset=json.loads(self.dataset_path.read_text(encoding='utf-8'))
        dataset['cases'][1]['id']=dataset['cases'][0]['id']
        with self.assertRaisesRegex(ValueError,'Duplicate'):
            validate_dataset(dataset,self.index)

    def test_dense_does_not_autodownload(self):
        with self.assertRaisesRegex(ValueError,'existing LOCAL model'):
            run_evaluation(self.root,self.index_path,self.dataset_path,methods=['hybrid'])

    def test_dense_unsupported_does_not_fake_bm25_abstention(self):
        # Emulates a dense backend that ranks a passage for an out-of-scope
        # question. The evaluator must record that as a safety failure.
        from types import SimpleNamespace
        class DenseAlwaysReturns:
            def retrieve(self, course_id, question, top_k=5, method='dense'):
                return [SimpleNamespace(section_id='02', source_pages=[1], chunk_id='fixture')]
        one=[{'id':'unsupported_fixture','course_id':pilot.COURSE_ID,
              'question':'quasar nebula superconductivity astrobiology',
              'language':'en','expected_status':'no_supported_evidence',
              'expected_sections':[]}]
        result=evaluate_one_method(self.root, self.index, one, method='dense',
                                   ranker=DenseAlwaysReturns(), index_path=self.index_path)
        self.assertEqual(result['routing_and_abstention']['correct'],0)
        self.assertEqual(result['case_results'][0]['observed_status'],'evidence_only')

    def test_project_footer_predicate_is_exact(self):
        self.assertTrue(_is_layout_artifact('REGISTERGUARD / RG-08 / 0114150    Unofficial project adaptation | 2 / 3'))
        self.assertTrue(_is_layout_artifact('Unofficial project adaptation | 2 / 3'))
        self.assertFalse(_is_layout_artifact('The course is a project adaptation of source learning outcomes.'))


if __name__ == '__main__':
    unittest.main()
