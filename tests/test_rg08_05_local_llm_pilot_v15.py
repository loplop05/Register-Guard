"""Mocked offline checks; never calls a remote model or touches repo/Index."""
from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.knowledge import rg08_05_local_llm_pilot_v15 as p
from src.knowledge import rg08_grounded_preview_v14 as v14


class DummyReranker:
    def __init__(self, model_dir, *, device):
        if device != 'cpu':raise AssertionError('must use local CPU model')

    def predict(self, pairs, *, batch_size, show_progress_bar):
        return [1.0] + [0.1] * (len(pairs)-1)


class TestRG0805(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.parent=Path(td.name)
        self.root=self.parent/'repo';self.root.mkdir()
        self.outdir=self.parent/'backup';self.outdir.mkdir()
        self.index=self.outdir/'index.json';self.index.write_text('{}',encoding='utf8')
        self.meta=self.outdir/'meta.json';self.review=self.outdir/'review.csv';self.report=self.outdir/'report.json'
        self.model=self.outdir/'model';self.model.mkdir()
        (self.model/'config.json').write_text('{}',encoding='utf8')
        (self.model/'model.safetensors').write_bytes(b'x')
        self.quote='freedom of expression and Internet censorship'
        self.question='Is freedom of expression included in the syllabus?'
        self.rows=[{'item_id':f'REV-{i+1:03}',
                    'question': self.question if i == 0 else f'other-{i}',
                    'exact_quote': self.quote,
                    'claimed_source_pages':'1','reviewer_quote_support':'full' if i<10 else 'partial' if i<16 else 'none',
                    'reviewer_syllabus_answerable':'yes','original_source_checked':'yes',
                    'reviewer_alias':'AI_Source_Review_Not_Human'} for i in range(20)]
        with self.review.open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=self.rows[0].keys());writer.writeheader();writer.writerows(self.rows)
        self.meta.write_text(json.dumps({'pilot_course_id':p.PILOT,'independent_human_reviews':0,
            'deployment_approval':False,'quote_support_counts':{'full':10,'partial':6,'none':4}}),encoding='utf8')
        self.chunk={'course_id':p.PILOT,'section_id':'02','chunk_id':'0114150-02-abcdef',
                    'source_pages':[1],'source_file':'source.pdf',
                    'text':'The syllabus includes '+self.quote+'.'}
        self.idx={'chunks':[self.chunk]}

    def valid(self):
        return patch.object(v14,'_sha',return_value=v14.FROZEN_INDEX_SHA256)

    def execute_pilot(self, question=None, **kw):
        with self.valid(),patch('src.knowledge.rg08_evaluation.check_index',return_value=self.idx):
            return p.run(self.root,self.index,self.review,self.meta,self.report,
                         question or self.question,**kw)

    def test_policy_english_routes_core(self):
        self.assertEqual(p.route_question('Can I register for this course?')['status'],'CORE_ONLY')

    def test_policy_arabic_routes_core(self):
        self.assertEqual(p.route_question('هل بقدر أسجل المادة؟')['status'],'CORE_ONLY')

    def test_current_exam_refused(self):
        self.assertEqual(p.route_question('شو رقم قاعة امتحان النصفي لهذا الفصل؟')['status'],'ABSTAINED')

    def test_empty_and_large_refused(self):
        self.assertEqual(p.route_question('')['reason'],'empty_question')
        self.assertEqual(p.route_question('x'*601)['reason'],'question_too_long')

    def test_reviewed_quote_only(self):
        r=self.execute_pilot()
        self.assertEqual(r['status'],'EVIDENCE_PREVIEW_ONLY')
        self.assertEqual(r['quoted_evidence'],self.quote)
        self.assertFalse(r['student_facing'])
        self.assertFalse(r['deployment_approved'])
        self.assertEqual(json.loads(self.report.read_text(encoding='utf8'))['status'],'EVIDENCE_PREVIEW_ONLY')

    def test_unreviewed_refused(self):
        self.assertEqual(self.execute_pilot('Question not reviewed')['reason'],'question_not_in_v13_review')

    def test_partial_refused(self):
        self.assertEqual(self.execute_pilot('other-10')['reason'],'quote_not_completely_supported')

    def test_model_not_used_when_no_evidence(self):
        def must_not_run(*args,**kwargs):raise AssertionError('No LLM should be called')
        r=self.execute_pilot('Not in review',generate=True,generator=must_not_run)
        self.assertEqual(r['status'],'ABSTAINED')

    def test_experimental_rejects_unsupported(self):
        def judge(q,cs):return {'verdict':'unsupported','passage_id':'none','exact_quote':'','reason':'unsupported'}
        r=self.execute_pilot('What does the course teach about ethics?',mode='experimental',reranker_path=self.model,
                   factory=DummyReranker,quote_judge=judge)
        self.assertEqual(r['reason'],'no_supported_quote')

    def test_experimental_requires_quote_directly_in_candidate(self):
        def judge(q,cs):return {'verdict':'supported','passage_id':'P1','exact_quote':'not part of the quote'*3,'reason':'yes'}
        r=self.execute_pilot('Does the syllabus include freedom of expression?',mode='experimental',reranker_path=self.model,
                   factory=DummyReranker,quote_judge=judge)
        self.assertEqual(r['status'],'ABSTAINED')

    def test_experimental_requires_coverage(self):
        def judge(q,cs):return {'verdict':'supported','passage_id':'P1','exact_quote':self.quote,'reason':'yes'}
        def covering(q,quote):return {'verdict':'unsupported','missing_requested_facts':['needed claim']}
        r=self.execute_pilot('Does the syllabus include freedom of expression?',mode='experimental',reranker_path=self.model,
                   factory=DummyReranker,quote_judge=judge,coverage_judge=covering)
        self.assertEqual(r['reason'],'quote_does_not_cover_complete_question')

    def test_experimental_good_candidate_still_unverified(self):
        def judge(q,cs):return {'verdict':'supported','passage_id':'P1','exact_quote':self.quote,'reason':'yes'}
        def covering(q,quote):return {'verdict':'supported','missing_requested_facts':[]}
        r=self.execute_pilot('Does the syllabus include freedom of expression?',mode='experimental',reranker_path=self.model,
                   factory=DummyReranker,quote_judge=judge,coverage_judge=covering)
        self.assertEqual(r['status'],'EVIDENCE_PREVIEW_ONLY')
        self.assertFalse(r['semantic_support_independently_verified'])

    def test_reviewed_generates_unverified_not_answered(self):
        def gen(q,e,*,model):
            self.assertEqual(model,'qwen3:4b')
            return {'status':'UNVERIFIED_LOCAL_LLM_DRAFT','draft':'Yes. [S1]','evidence':e}
        r=self.execute_pilot(generate=True,generator=gen)
        self.assertEqual(r['status'],'UNVERIFIED_LOCAL_LLM_DRAFT')
        self.assertEqual(r['evidence']['quoted_evidence'],self.quote)

    def test_draft_generation_preserves_original_quote_without_copying(self):
        evidence={'status':'EVIDENCE_PREVIEW_ONLY','quoted_evidence':self.quote,'citation_id':'[S1]'}
        def api(_):return {'response':json.dumps({'draft':'The course includes freedom of expression.'})}
        result=p.draft_generate(self.question,evidence,call=api)
        self.assertEqual(result['status'],'UNVERIFIED_LOCAL_LLM_DRAFT')
        self.assertIn('[S1]',result['draft'])
        self.assertEqual(result['evidence']['quoted_evidence'],self.quote)

    def test_draft_generation_rejects_unsupported(self):
        evidence={'status':'EVIDENCE_PREVIEW_ONLY','quoted_evidence':self.quote}
        result=p.draft_generate(self.question,evidence,call=lambda _: {'response':json.dumps({'draft':'NO_SUPPORTED_EVIDENCE'})})
        self.assertEqual(result['status'],'ABSTAINED')

    def test_draft_generation_rejects_invalid_json_shape(self):
        evidence={'status':'EVIDENCE_PREVIEW_ONLY','quoted_evidence':self.quote}
        result=p.draft_generate(self.question,evidence,call=lambda _: {'response':json.dumps({'draft':'Yes','bad':'x'})})
        self.assertEqual(result['status'],'ABSTAINED')

    def test_no_overwriting_repo_outputs(self):
        with self.assertRaisesRegex(ValueError,'outside'):
            p.run(self.root,self.index,self.review,self.meta,self.root/'unsafe.json','A')

    def test_no_overwriting_input(self):
        with self.assertRaisesRegex(ValueError,'overwrite'):
            p.run(self.root,self.index,self.review,self.meta,self.index,'A')

    def test_index_change_stops(self):
        with self.assertRaisesRegex(ValueError,'SHA changed'):
            p.run(self.root,self.index,self.review,self.meta,self.report,'A')


if __name__=='__main__':unittest.main()
