"""Offline tests for v12 (no Ollama required)."""
import csv
import json
import tempfile
import unittest
from pathlib import Path

from src.knowledge import rg08_claim_rubric_probe_v12 as v12

Q='The syllabus covers privacy, professional ethics, and student presentations.'
C={'course_id':'0114150','section_id':'02','chunk_id':'0114150-02-example',
   'source_pages':[1],'text':Q}

class V12Tests(unittest.TestCase):
    def test_no_generic_missing_aspects_prompt(self):
        p=v12.claim_prompt('Is freedom of expression included?','freedom of expression')
        self.assertIn('Do NOT demand a date, week',p)
        self.assertIn('ONLY constraints stated',p)
    def test_prompt_check_multi_fact(self):
        self.assertIn('BOTH must be supported',v12.claim_prompt('Are A and B taught?','A only'))
    def test_prompt_avoids_copy_errors(self):
        p=v12.claim_prompt('Reynolds?','George Reynolds (2019)')
        self.assertIn('Do NOT copy, repair, reformat',p)
        self.assertNotIn('supporting_span',p)
    def test_supported_is_candidate_not_approval(self):
        r=v12.validate_judgment({'verdict':'supported','missing_requested_facts':[]},Q)
        self.assertEqual(r['decision'],'candidate_supported_needs_human_review')
    def test_missing_reported_never_accept(self):
        r=v12.validate_judgment({'verdict':'supported','missing_requested_facts':['Kubernetes']},Q)
        self.assertEqual(r['decision'],'abstained')
    def test_unsupported_abstains(self):
        self.assertEqual(v12.validate_judgment({'verdict':'unsupported','missing_requested_facts':['room']},Q)['decision'],'abstained')
    def test_uncertain_abstains(self):
        self.assertEqual(v12.validate_judgment({'verdict':'uncertain','missing_requested_facts':[]},Q)['decision'],'abstained')
    def test_invalid_key_abstains(self):
        self.assertEqual(v12.validate_judgment({'verdict':'supported','missing_requested_facts':[],'span':'fabricated'},Q)['decision'],'abstained')
    def test_missing_quote_abstains(self):
        self.assertEqual(v12.validate_judgment({'verdict':'supported','missing_requested_facts':[]},'')['decision'],'abstained')
    def test_bogus_missing_facts_shape_abstains(self):
        self.assertEqual(v12.validate_judgment({'verdict':'supported','missing_requested_facts':'none'},Q)['decision'],'abstained')
    def test_model_error_is_recorded_and_abstains(self):
        r=v12.evaluate([{'provisional_label':'positive','question':'a','quote':Q}],lambda q,qt:(_ for _ in ()).throw(TimeoutError()))
        self.assertEqual(r['summary']['model_errors'],1)
        self.assertEqual(r['summary']['positive_candidates'],0)
    def test_quote_source_match(self):
        row={'quote':'privacy, professional ethics','source_pages':[1],'section_id':'02'}
        self.assertEqual(v12.verify_quote(row,{'chunks':[C]}),C['chunk_id'])
    def test_quote_wrong_source_page_refuses(self):
        row={'quote':'privacy, professional ethics','source_pages':[2],'section_id':'02'}
        with self.assertRaisesRegex(ValueError,'mismatched quote'):
            v12.verify_quote(row,{'chunks':[C]})
    def test_quote_wrong_course_refuses(self):
        row={'quote':'privacy, professional ethics','source_pages':[1],'section_id':'02'}
        with self.assertRaises(ValueError):
            v12.verify_quote(row,{'chunks':[{**C,'course_id':'unapproved'}]})
    def test_trace_wrong_index_hash_refuses(self):
        d={'schema_version':v12.V11_SCHEMA,'status':'DIAGNOSTIC_ONLY','pilot_course_id':'0114150',
           'mode':'audit','index_sha256':'bad','cases':[]}
        with self.assertRaisesRegex(ValueError,'Stale'):
            v12.check_trace(d,mode='audit',index_sha='other',index={'chunks':[C]})
    def test_trace_happy(self):
        d={'schema_version':v12.V11_SCHEMA,'status':'DIAGNOSTIC_ONLY','pilot_course_id':'0114150',
           'mode':'audit','index_sha256':'good','cases':[{'case_id':'1','label':'positive',
           'question':'Is privacy discussed?', 'split':'holdout_positive',
           'quote':'privacy, professional ethics','source_pages':[1],'section_id':'02'}]}
        r=v12.check_trace(d,mode='audit',index_sha='good',index={'chunks':[C]})
        self.assertEqual(r[0]['chunk_id'],C['chunk_id'])
    def test_review_sheet_has_blank_human_labels(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'review.csv'
            r={'mode':'audit','case_id':'1','provisional_label':'positive','question':'x',
               'quote':Q,'chunk_id':'x','source_pages':[1],
               'decision':'candidate_supported_needs_human_review'}
            v12.write_review_csv(path,[r])
            with path.open(encoding='utf-8-sig',newline='') as f:
                data=list(csv.DictReader(f))
            self.assertEqual(data[0]['reviewer_supports_quote'],'')
    def test_paths_outside(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)/'repo';root.mkdir()
            with self.assertRaisesRegex(ValueError,'outside repository'):
                v12._ensure_outside(root,Path(td)/'idx.json',root/'accident.json')
    def test_distinct_paths_required(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)/'repo';root.mkdir()
            p=Path(td)/'idx.json'
            with self.assertRaisesRegex(ValueError,'separate paths'):
                v12._ensure_outside(root,p,p)

if __name__=='__main__':unittest.main()
