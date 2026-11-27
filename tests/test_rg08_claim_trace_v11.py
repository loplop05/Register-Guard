"""RG08 v11: offline tests verify trace and fail-closed behavior only."""
import unittest
from src.knowledge import rg08_claim_trace_v11 as m

QUOTE='The source discusses professional codes and cybercrime.'
CHUNK={'course_id':'0114150','section_id':'02','source_pages':[1], 'text':QUOTE,'chunk_id':'x'}

class TraceTests(unittest.TestCase):
    def test_audit_extracts_only_previous_candidates(self):
        report={'cases':[{'split':'holdout_positive','label':'positive','question':'q',
                  'outcome':{'decision':'candidate_supported_needs_human_review','exact_quote':QUOTE,
                             'section_id':'02','source_pages':[1]}},
                         {'label':'negative','question':'n','outcome':{'decision':'abstained'}}]}
        self.assertEqual(len(m.extract_audit(report)),1)

    def test_extract_fresh_provenance(self):
        report={'cases':[{'id':'one','label':'positive','question':'q','source_pages':[1],
                 'quote':QUOTE,'v9_decision':'candidate_supported_needs_human_review'}]}
        self.assertEqual(len(m.extract_fresh(report,{'chunks':[CHUNK]})),1)

    def test_extract_fresh_tampered_quote_refuses(self):
        report={'cases':[{'id':'one','label':'positive','question':'q','source_pages':[1],
                 'quote':'Unrelated fake quote','v9_decision':'candidate_supported_needs_human_review'}]}
        with self.assertRaisesRegex(ValueError,'approved index'):
            m.extract_fresh(report,{'chunks':[CHUNK]})

    def test_fresh_wrong_pages_refuses(self):
        report={'cases':[{'id':'one','label':'positive','question':'q','source_pages':[2],
                 'quote':QUOTE,'v9_decision':'candidate_supported_needs_human_review'}]}
        with self.assertRaises(ValueError):m.extract_fresh(report,{'chunks':[CHUNK]})

    def test_trace_raw_not_covered_recorded(self):
        row={'question':'q','quote':QUOTE,'label':'positive'}
        out=m.inspect([row],lambda q,s:{'verdict':'not_covered',
                          'missing_aspects':['particular detail'],'supporting_span':''})
        c=out['cases'][0]
        self.assertEqual(c['verdict'],'not_covered')
        self.assertEqual(c['missing_aspects'],['particular detail'])
        self.assertEqual(out['summary']['accepted_positives'],0)

    def test_trace_raw_covered_recorded(self):
        row={'question':'q','quote':QUOTE,'label':'positive'}
        out=m.inspect([row],lambda q,s:{'verdict':'covered',
                          'missing_aspects':[],'supporting_span':QUOTE})
        self.assertEqual(out['summary']['accepted_positives'],1)
        self.assertTrue(out['cases'][0]['supporting_span_in_quote'])

    def test_negative_candidate_flagged(self):
        row={'question':'kubernetes?','quote':QUOTE,'label':'negative'}
        out=m.inspect([row],lambda q,s:{'verdict':'covered',
                          'missing_aspects':[],'supporting_span':QUOTE})
        self.assertEqual(out['summary']['accepted_negatives'],1)

    def test_model_exception_does_not_approve(self):
        row={'question':'q','quote':QUOTE,'label':'positive'}
        def bad(q,s):raise TimeoutError('test')
        out=m.inspect([row],bad)
        self.assertEqual(out['cases'][0]['validated_decision'],'abstained')
        self.assertEqual(out['summary']['model_errors'],1)

    def test_short_span_is_not_evidence(self):
        row={'question':'q','quote':QUOTE,'label':'positive'}
        out=m.inspect([row],lambda q,s:{'verdict':'covered',
                       'missing_aspects':[],'supporting_span':'cybercrime'})
        self.assertEqual(out['cases'][0]['validated_reason'],'unsupported_claim_span')

    def test_invalid_raw_response_fails_closed(self):
        row={'question':'q','quote':QUOTE,'label':'positive'}
        out=m.inspect([row],lambda q,s:[])
        self.assertEqual(out['summary']['model_errors'],1)

    def test_fresh_wrong_course_chunk_refuses(self):
        self.assertFalse(m._allowed_quote(QUOTE,[1],{'chunks':[dict(CHUNK,course_id='0000000')]}))

if __name__=='__main__': unittest.main()
