"""Synthetic no-network tests; no pretrained model required."""
import copy
import unittest
from src.knowledge.rg08_reranker_probe_analysis import validate_stress, inspect_scores

CHUNKS=[{'chunk_id':'a','section_id':'02','text':'professional ethics privacy','source_pages':[1]},
        {'chunk_id':'b','section_id':'04','text':'weekly computer crimes','source_pages':[3,4]}]

class ProbeAnalysisTests(unittest.TestCase):
    def test_stress_rejects_core_routing(self):
        with self.assertRaises(ValueError):
            validate_stress({'schema_version':'rg08_reranker_stress_v1','pilot_course_id':'0114150',
                             'cases':[{'id':str(i),'language':'en','expected_status':'no_supported_evidence',
                                       'question':'Can I register 0114150?'} for i in range(8)]},set())
    def test_stress_rejects_overlap(self):
        cases=[{'id':str(i),'language':'en','expected_status':'no_supported_evidence',
                'question':'unique q '+str(i)} for i in range(8)]
        with self.assertRaises(ValueError):
            validate_stress({'schema_version':'rg08_reranker_stress_v1','pilot_course_id':'0114150','cases':cases},{'unique q 3'})
    def test_stress_rejects_duplicates(self):
        cases=[{'id':str(i),'language':'en','expected_status':'no_supported_evidence',
                'question':'duplicate'} for i in range(8)]
        with self.assertRaises(ValueError):
            validate_stress({'schema_version':'rg08_reranker_stress_v1','pilot_course_id':'0114150','cases':cases},set())
    def test_stress_valid(self):
        cases=[{'id':str(i),'language':'ar' if i%2 else 'en', 'expected_status':'no_supported_evidence',
                'question':'fresh '+str(i)} for i in range(8)]
        self.assertEqual(len(validate_stress({'schema_version':'rg08_reranker_stress_v1','pilot_course_id':'0114150', 'cases':cases},set())),8)
    def test_probe_mismatch_fails(self):
        with self.assertRaises(ValueError):inspect_scores([{'group':'cal_positive','label':'positive','question':'q'}],[],CHUNKS,0)
    def test_nonfinite_fails(self):
        with self.assertRaises(ValueError):inspect_scores([{'group':'cal_positive','label':'positive','question':'q'}],[[float('nan'),0.2]],CHUNKS,0)
    def test_conservative_outcomes(self):
        ps=[{'group':'cal_positive','label':'positive','question':'p'},
            {'group':'holdout_negative','label':'negative','question':'n'},
            {'group':'stress_negative','label':'negative','question':'n2'}]
        d=inspect_scores(ps,[[0.6,0.1],[0.8,0.2],[-0.5,-1]],CHUNKS,0.5)
        self.assertEqual(d['counts']['holdout_negative']['false_evidence'],1)
        self.assertEqual(d['counts']['stress_negative']['false_evidence'],0)
        self.assertEqual(d['cases'][1]['top_evidence'][0]['chunk_id'],'a')
        self.assertEqual(d['cases'][1]['error_type'],'FALSE_EVIDENCE')
    def test_low_positive_is_abstention(self):
        d=inspect_scores([{'group':'cal_positive','label':'positive','question':'q'}],[[0.1,0.2]],CHUNKS,0.5)
        self.assertEqual(d['cases'][0]['error_type'],'FALSE_ABSTENTION')
        self.assertEqual(d['counts']['cal_positive']['false_abstention'],1)

if __name__=='__main__': unittest.main()
