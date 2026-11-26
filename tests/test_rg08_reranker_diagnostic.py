"""No-model tests for V6 diagnostic logic. Does not download or execute models."""
import unittest
from src.knowledge.rg08_reranker_diagnostic import (
    classification_summary, validate_probe_sets,score_pieces,_rank_cases
)

class DummyReranker:
    def predict(self,pairs,**kw):
        return [0.9 if 'good' in q and 'good' in text else -0.2 for q,text in pairs]

class DiagnosticTests(unittest.TestCase):
    def test_overlap_has_no_candidate(self):
        d=classification_summary([0.6,0.4],[0.1,0.7],[0.9],[0.2], margin=0.02)
        self.assertEqual(d['status'],'NOT_SEPARABLE_DIAGNOSTIC_ONLY')
        self.assertIsNone(d['candidate_threshold_for_diagnostics_only'])
    def test_holdout_fail_is_visible(self):
        d=classification_summary([0.7,0.8],[0.1,0.2],[0.4],[0.65], margin=0.02)
        self.assertEqual(d['status'],'HOLDOUT_FAILED_DIAGNOSTIC_ONLY')
    def test_holdout_success_still_diagnostic(self):
        d=classification_summary([0.7,0.8],[0.1,0.2],[0.75],[0.15], margin=0.02)
        self.assertEqual(d['status'],'HOLDOUT_SEPARATED_DIAGNOSTIC_ONLY')
    def test_insufficient_margin_stays_unapproved(self):
        d=classification_summary([0.81],[0.8],[0.9],[0.5],margin=0.02)
        self.assertEqual(d['status'],'NOT_SEPARABLE_DIAGNOSTIC_ONLY')
    def test_duplicates_in_probe_sets_stop(self):
        q={'positive_queries':['good','good'],'negative_queries':['bad'], 'schema_version':'rg08_gate_probes_v1','pilot_course_id':'0114150'}
        self.assertRaises(ValueError,validate_probe_sets,q,q,{'cases':[]})
    def test_cross_split_leakage_stops(self):
        a={'positive_queries':['good'],'negative_queries':['bad'], 'schema_version':'rg08_gate_probes_v1','pilot_course_id':'0114150'}
        b={'positive_queries':['fresh'],'negative_queries':['good'],'schema_version':'rg08_gate_probes_v1','pilot_course_id':'0114150'}
        self.assertRaises(ValueError,validate_probe_sets,a,b,{'cases':[]})
    def test_scores_require_exact_count(self):
        self.assertEqual(score_pieces(DummyReranker(),['good'],[{'text':'good here'},{'text':'other here'}]),[[0.9,-0.2]])
    def test_rank_cases_returns_metrics(self):
        chunks=[{'chunk_id':'c2','section_id':'02','text':'good here'}, {'chunk_id':'c3','section_id':'03','text':'other here'}]
        cases=[{'id':'goodq','question':'good','expected_status':'evidence_only','expected_sections':['02'],'language':'en'}]
        result=_rank_cases(DummyReranker(),cases,chunks)
        self.assertEqual(result['metrics']['en']['Hit@3'],1.0)
        self.assertEqual(result['case_results'][0]['top5_sections'][0],'02')

if __name__=='__main__':unittest.main()
