"""v10 offline tests: fail-closed claim verification and provenance."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.knowledge import rg08_claim_coverage_diagnostic as v10

QUOTE='The course covers privacy, electronic surveillance and professional ethics in IT organizations.'
CHUNK={'chunk_id':'0114150-02-x','course_id':'0114150','section_id':'02','source_file':'original.pdf','source_pages':[1],'text':QUOTE}


class CoverageTests(unittest.TestCase):
    def test_supported_span(self):
        obj=v10.validate_claim({'verdict':'covered','missing_aspects':[],
            'supporting_span':'privacy, electronic surveillance'},QUOTE)
        self.assertEqual(obj['decision'],'candidate_supported_needs_human_review')

    def test_missing_aspects_forces_abstention(self):
        obj=v10.validate_claim({'verdict':'covered','missing_aspects':['Kubernetes'],
            'supporting_span':'privacy, electronic surveillance'},QUOTE)
        self.assertEqual(obj['decision'],'abstained')

    def test_nonliteral_claim_span_forces_abstention(self):
        obj=v10.validate_claim({'verdict':'covered','missing_aspects':[],
            'supporting_span':'The course teaches Kubernetes.'},QUOTE)
        self.assertEqual(obj['reason'],'unsupported_claim_span')

    def test_short_span_forces_abstention(self):
        obj=v10.validate_claim({'verdict':'covered','missing_aspects':[],
            'supporting_span':'privacy'},QUOTE)
        self.assertEqual(obj['reason'],'unsupported_claim_span')

    def test_uncertain_forces_abstention(self):
        obj=v10.validate_claim({'verdict':'uncertain','missing_aspects':['date'],
            'supporting_span':''},QUOTE)
        self.assertEqual(obj['decision'],'abstained')

    def test_unknown_verdict_forces_abstention(self):
        self.assertEqual(v10.validate_claim({'verdict':'possibly'},QUOTE)['decision'],'abstained')

    def test_invalid_list_forces_abstention(self):
        self.assertEqual(v10.validate_claim({'verdict':'covered','missing_aspects':'none','supporting_span':QUOTE},QUOTE)['reason'],'malformed_missing_aspects')

    def test_question_prompt_requires_all_aspects(self):
        s=v10.claim_prompt('Which Kubernetes exercises in week 12?','week 12 - project task 1')
        self.assertIn('ALL essential aspects',s)
        self.assertIn('particular technology',s)
        self.assertIn('week 12 - project task 1',s)

    def test_existing_v9_abstention_kept(self):
        d={'cases':[{'question':'a?','label':'negative','split':'holdout_negative','outcome':{'decision':'abstained','reason':'unsupported'}}]}
        result=v10.audit_existing(d,lambda q,s: (_ for _ in ()).throw(RuntimeError('Must not judge')))
        self.assertEqual(result['counts']['negative_false_evidence_candidates'],0)
        self.assertEqual(result['cases'][0]['decision'],'abstained')

    def test_existing_v9_candidate_rechecked(self):
        d={'cases':[{'question':'Kubernetes?','label':'negative','split':'stress_negative',
           'outcome':{'decision':'candidate_supported_needs_human_review','exact_quote':QUOTE,'chunk_id':'0114150-02-x'}}]}
        result=v10.audit_existing(d,lambda q,s:{'verdict':'not_covered','missing_aspects':['Kubernetes'],'supporting_span':''})
        self.assertEqual(result['counts']['negative_false_evidence_candidates'],0)

    def test_critic_timeout_forces_abstention(self):
        ans=v10._evaluate_candidate('Question',QUOTE,lambda q,s:(_ for _ in ()).throw(TimeoutError()))
        self.assertEqual(ans['decision'],'abstained')

    def test_wrong_snapshot_hash_refuses(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)/'repo';root.mkdir()
            idx=Path(temp)/'idx.json';idx.write_text('{}')
            p=Path(temp)/'v9.json';p.write_text(json.dumps({'schema_version':'rg08_answerability_diagnostic_v1',
                'status':'DIAGNOSTIC_ONLY_NOT_INSTALLED','pilot_course_id':'0114150',
                'index_sha256':'incorrect','cases':[{'question':'a','outcome':{'decision':'abstained'}}]}))
            with self.assertRaisesRegex(ValueError,'Stale/foreign'):
                v10._checked_v9(root,idx,Path(temp)/'out.json',p,{'chunks':[CHUNK]})

    def test_tampered_quote_refuses(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)/'repo';root.mkdir()
            idx=Path(temp)/'idx.json';idx.write_text('{}')
            p=Path(temp)/'v9.json';p.write_text(json.dumps({'schema_version':'rg08_answerability_diagnostic_v1',
                'status':'DIAGNOSTIC_ONLY_NOT_INSTALLED','pilot_course_id':'0114150',
                'index_sha256':v10.v9.sha(idx),'cases':[{'question':'a','outcome':{
                'decision':'candidate_supported_needs_human_review','chunk_id':CHUNK['chunk_id'],
                'section_id':'02','source_pages':[1],'source_file':'original.pdf',
                'exact_quote':'not in the actual document'}}]}))
            with self.assertRaisesRegex(ValueError,'not found verbatim'):
                v10._checked_v9(root,idx,Path(temp)/'out.json',p,{'chunks':[CHUNK]})

    def test_output_inside_repo_refuses(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/'repo';root.mkdir()
            with self.assertRaisesRegex(ValueError,'outside repo'):
                v10._out_safe(root,Path(t)/'index.json',root/'out.json')

    def test_challenge_duplicate_refuses(self):
        cases=[{'id':str(i),'label':'negative','language':'ar' if i%2 else 'en','question':'Repeated'} for i in range(16)]
        with self.assertRaisesRegex(ValueError,'duplicates'):
            v10.validate_challenge({'schema_version':v10.CHALLENGE_SCHEMA,'pilot_course_id':'0114150','cases':cases},set())

    def test_new_challenge_shape(self):
        doc=json.loads((Path(__file__).resolve().parents[1]/'data/knowledge/evaluation/rg08_pilot_0114150_challenge_v10.json').read_text(encoding='utf8'))
        rows=v10.validate_challenge(doc,set())
        self.assertEqual(len(rows),20)

    def test_new_challenge_reuses_previous_questions_refuses(self):
        doc=json.loads((Path(__file__).resolve().parents[1]/'data/knowledge/evaluation/rg08_pilot_0114150_challenge_v10.json').read_text(encoding='utf8'))
        with self.assertRaisesRegex(ValueError,'duplicates previously'):
            v10.validate_challenge(doc,{doc['cases'][0]['question'].casefold()})

    def test_fresh_mock_model_and_judges(self):
        # Tests run with no local models or network; mock scoring is deterministic.
        class MockReranker:pass
        cases=[{'id':'a','question':'What ethics?', 'label':'positive','language':'en'},
               {'id':'b','question':'What volcano?', 'label':'negative','language':'en'}]
        with patch('src.knowledge.rg08_reranker_diagnostic.score_pieces',return_value=[[1.0],[1.0]]):
            out=v10.evaluate_fresh(cases,{'chunks':[CHUNK]},reranker=MockReranker(),
                first_judge=lambda q,ch:({'verdict':'supported','passage_id':'P1','exact_quote':QUOTE} if 'ethics' in q
                     else {'verdict':'unsupported','passage_id':'none','exact_quote':''}),
                critic=lambda q,qt:{'verdict':'covered','missing_aspects':[],
                       'supporting_span':'privacy, electronic surveillance'})
        self.assertEqual(out['counts']['positive_candidates'],1)
        self.assertEqual(out['counts']['negative_false_evidence_candidates'],0)


if __name__=='__main__':unittest.main()
