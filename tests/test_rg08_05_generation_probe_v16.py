"""V16 mocked offline tests; never contacts Ollama or changes the repository."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.knowledge import rg08_05_generation_probe_v16 as p


class TestRG0805GenerationV16(unittest.TestCase):
    def setUp(self):
        self.q = 'Does the reference list include a book by George Reynolds?'
        self.e = {'status': 'EVIDENCE_PREVIEW_ONLY',
                  'quoted_evidence': 'George Reynolds, Ethics in Information Technology, 6th ed. (2019).',
                  'section_id': '07', 'citation_id': '[S1]', 'source_pages': [1]}

    def response(self, decision='answer', draft='The references list a book by George Reynolds.', reason='name in reference list'):
        return {'response': json.dumps({'decision': decision, 'draft': draft, 'reason': reason})}

    def test_prompt_includes_grounded_section_and_syllabus_meaning(self):
        prompt=p.make_prompt(self.q,self.e)
        self.assertIn('Course References',prompt)
        self.assertIn('syllabus',prompt)
        self.assertIn(self.e['quoted_evidence'],prompt)
        self.assertIn('do not',prompt.lower())

    def test_answer_is_unverified_and_cited_once(self):
        out=p.draft(self.q,self.e,call=lambda _:self.response())
        self.assertEqual(out['status'],'UNVERIFIED_LOCAL_LLM_DRAFT')
        self.assertEqual(out['draft'].count('[S1]'),1)
        self.assertEqual(out['evidence']['quoted_evidence'],self.e['quoted_evidence'])

    def test_existing_citation_not_repeated(self):
        out=p.draft(self.q,self.e,call=lambda _:self.response(draft='It is in the list. [S1]'))
        self.assertEqual(out['draft'],'It is in the list. [S1]')

    def test_abstention_retains_reason(self):
        out=p.draft(self.q,self.e,call=lambda _:self.response('abstain','', 'not enough material'))
        self.assertEqual(out['status'],'ABSTAINED')
        self.assertEqual(out['model_reason'],'not enough material')

    def test_malformed_json_fails_closed(self):
        out=p.draft(self.q,self.e,call=lambda _:{'response':'{broken'})
        self.assertEqual(out['status'],'ABSTAINED')

    def test_extra_json_field_fails_closed(self):
        out=p.draft(self.q,self.e,call=lambda _:{'response':json.dumps({'decision':'answer','draft':'yes','reason':'ok','extra':0})})
        self.assertEqual(out['reason'],'invalid_generator_json_shape')

    def test_unknown_section_never_calls_model(self):
        def no(_):raise AssertionError('should not call model')
        out=p.draft(self.q,{**self.e,'section_id':'01'},call=no)
        self.assertEqual(out['reason'],'unknown_evidence_section')

    def test_no_evidence_never_calls_model(self):
        out=p.draft(self.q,{'status':'ABSTAINED'},call=lambda _:self.fail('model should not run'))
        self.assertEqual(out['reason'],'missing_validated_preview_evidence')

    def test_negative_operational_query_never_calls_model(self):
        out=p.draft('What is the current 2026 tuition fee?', self.e,
                    call=lambda _:self.fail('model should not run'))
        self.assertEqual(out['status'],'ABSTAINED')

    def test_model_fabricates_core_answer_denied(self):
        out=p.draft(self.q,self.e,call=lambda _:self.response(draft='You are eligible to register for this course.'))
        self.assertEqual(out['status'],'ABSTAINED')

    def test_bad_model_name_denied(self):
        out=p.draft(self.q,self.e,model='qwen3:4b/../../',call=lambda _:self.fail('no call'))
        self.assertEqual(out['reason'],'invalid_local_model_name')

    def test_excessively_long_draft_denied(self):
        out=p.draft(self.q,self.e,call=lambda _:self.response(draft='a'*601))
        self.assertEqual(out['status'],'ABSTAINED')

    def test_question_presets_are_distinct(self):
        self.assertEqual(len(p.SMOKE_CASES),4)
        self.assertEqual(len(set(x[0] for x in p.SMOKE_CASES)),4)

    def test_run_stays_outside_repo_and_does_not_call_model_for_negative(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)/'repo';root.mkdir()
            backup=Path(temp)/'backup';backup.mkdir()
            idx=backup/'index.json';idx.write_text('{}')
            rev=backup/'rev.csv';rev.write_text('foo')
            meta=backup/'meta.json';meta.write_text('{}')
            out=backup/'report.json'
            def selector(q,index,rows):
                if q==self.q:return dict(self.e)
                return {'status':'ABSTAINED','reason':'question_not_in_v13_review'}
            with patch.object(p.v14,'load_preconditions',return_value=({},[])),patch.object(p.v14,'select_evidence',side_effect=selector):
                result=p.run(root,idx,rev,meta,out,questions=(('yes',self.q),('no','not in v13')),call=lambda _:self.response())
            self.assertEqual(result['counts']['generated_unverified_drafts'],1)
            self.assertEqual(result['counts']['abstained'],1)
            self.assertFalse(result['student_facing'])
            self.assertFalse(result['deployment_approved'])
            self.assertTrue(out.exists())

    def test_run_blocks_output_inside_repo(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)/'repo';root.mkdir()
            backup=Path(temp)/'backup';backup.mkdir()
            with self.assertRaisesRegex(ValueError,'outside'):
                p.run(root,backup/'index.json',backup/'review.csv',backup/'meta.json',root/'unsafe.json')

    def test_connection_error_is_abstention(self):
        out=p.draft(self.q,self.e,call=lambda _:(_ for _ in ()).throw(TimeoutError('timeout')))
        self.assertEqual(out['status'],'ABSTAINED')
        self.assertEqual(out['error_type'],'TimeoutError')

    def test_quote_empty_or_overlong_denied(self):
        for text in ('','x'*7000):
            with self.subTest(text_len=len(text)):
                out=p.draft(self.q,{**self.e,'quoted_evidence':text},call=lambda _:self.fail('no model'))
                self.assertEqual(out['reason'],'invalid_source_quote')


if __name__=='__main__':unittest.main()
