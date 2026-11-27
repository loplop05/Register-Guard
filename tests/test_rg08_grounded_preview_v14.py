"""Offline tests; no Ollama, network, Git, or index writes."""
from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.knowledge import rg08_grounded_preview_v14 as preview


class RG08GroundedPreviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'repo'
        self.root.mkdir()
        self.parent = Path(self.temp.name) / 'out'
        self.parent.mkdir()
        self.index = self.parent / 'index.json'
        self.index.write_text('{}', encoding='utf-8')
        self.review = self.parent / 'review.csv'
        self.meta = self.parent / 'meta.json'
        self.meta.write_text(json.dumps({
            'pilot_course_id':'0114150', 'independent_human_reviews':0,
            'deployment_approval':False,
            'quote_support_counts':{'full':10,'partial':6,'none':4},
        }), encoding='utf-8')
        self.q='Is freedom of expression included in the syllabus?'
        self.quote='freedom of expression and Internet censorship'
        self.r = [{'item_id':f'REV-{i+1:03}',
                   'question': self.q if i == 0 else f'question-{i+1}',
                   'exact_quote': self.quote if i == 0 else f'quote-{i+1}',
                   'claimed_source_pages':'1',
                   'reviewer_quote_support':'full' if i<10 else 'partial' if i<16 else 'none',
                   'reviewer_syllabus_answerable':'yes',
                   'original_source_checked':'yes',
                   'reviewer_alias':'AI_Source_Review_Not_Human'}
                  for i in range(20)]
        self.fields=list(self.r[0].keys())
        self._write_review()
        self.index_obj={'chunks':[{'chunk_id':'0114150-02-abcdef','course_id':'0114150',
            'section_id':'02','source_pages':[1],'source_file':'original.pdf',
            'text':'Discussed: '+self.quote+'.'}]}

    def _write_review(self):
        with self.review.open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=self.fields);w.writeheader();w.writerows(self.r)

    def test_load_valid_ai_review_with_approved_snapshot(self):
        with patch.object(preview,'_sha',return_value=preview.FROZEN_INDEX_SHA256), \
             patch('src.knowledge.rg08_evaluation.check_index',return_value=self.index_obj):
            idx,rows=preview.load_preconditions(self.root,self.index,self.review,self.meta)
        self.assertEqual(len(rows),20)
        self.assertIs(idx,self.index_obj)

    def test_reject_index_changed(self):
        with self.assertRaisesRegex(ValueError,'SHA changed'):
            preview.load_preconditions(self.root,self.index,self.review,self.meta)

    def test_reject_review_inside_repo(self):
        with self.assertRaises(ValueError):
            preview.load_preconditions(self.root,self.index,self.root/'review.csv',self.meta)

    def test_reject_fake_human_review(self):
        self.r[0]['reviewer_alias']='Human X';self._write_review()
        with patch.object(preview,'_sha',return_value=preview.FROZEN_INDEX_SHA256), \
             patch('src.knowledge.rg08_evaluation.check_index',return_value=self.index_obj):
            with self.assertRaisesRegex(ValueError,'AI-attributed'):
                preview.load_preconditions(self.root,self.index,self.review,self.meta)

    def test_full_quote_returns_evidence_preview_not_answer(self):
        result=preview.select_evidence(self.q,self.index_obj,self.r)
        self.assertEqual(result['status'],'EVIDENCE_PREVIEW_ONLY')
        self.assertEqual(result['quoted_evidence'],self.quote)
        self.assertNotIn('draft',result)

    def test_partial_and_unreviewed_fail_closed(self):
        self.assertEqual(preview.select_evidence('question-11',self.index_obj,self.r)['status'],'ABSTAINED')
        self.assertEqual(preview.select_evidence('anything else',self.index_obj,self.r)['status'],'ABSTAINED')

    def test_wrong_index_quote_is_rejected(self):
        self.index_obj['chunks'][0]['text']='nothing relevant'
        self.assertEqual(preview.select_evidence(self.q,self.index_obj,self.r)['status'],'ABSTAINED')

    def test_core_question_never_reaches_generation(self):
        got=preview.select_evidence('Can I register for this course?',self.index_obj,self.r)
        self.assertEqual(got['status'],'CORE_ONLY')

    def test_generation_requires_original_quote(self):
        ev=preview.select_evidence(self.q,self.index_obj,self.r)
        def corrupt(_): return {'response':json.dumps({'draft':'Yes','quote':'fake quote'})}
        result=preview.local_generate(self.q,ev,call=corrupt)
        self.assertEqual(result['status'],'ABSTAINED')

    def test_generation_draft_stays_unverified(self):
        ev=preview.select_evidence(self.q,self.index_obj,self.r)
        def generate(_): return {'response':json.dumps({'draft':'It lists freedom of expression.','quote':self.quote})}
        result=preview.local_generate(self.q,ev,call=generate)
        self.assertEqual(result['status'],'UNVERIFIED_LOCAL_LLM_DRAFT')
        self.assertIn('NOT checked',result['warning'])

    def test_generation_unsupported_stays_abstained(self):
        ev=preview.select_evidence(self.q,self.index_obj,self.r)
        def generate(_): return {'response':json.dumps({'draft':'NO_SUPPORTED_EVIDENCE','quote':self.quote})}
        result=preview.local_generate(self.q,ev,call=generate)
        self.assertEqual(result['status'],'ABSTAINED')


if __name__=='__main__': unittest.main()
