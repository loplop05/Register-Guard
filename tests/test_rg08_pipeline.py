"""Synthetic fixtures only: no institutional syllabus is auto-approved."""
from __future__ import annotations
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from copy import deepcopy
import fitz

from src.knowledge.rg08_audit import audit_corpus, write_audit_files
from src.knowledge.rg08_corpus import build_corpus
from src.knowledge.rg08_retriever import Retriever, tokenize
from src.knowledge.rg08_service import retrieve_syllabus, is_core_question

CID='0142339'


class RG08Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        (self.root/'data/plan').mkdir(parents=True)
        (self.root/'data/knowledge/metadata').mkdir(parents=True)
        (self.root/'data/knowledge/raw').mkdir(parents=True)
        (self.root/'data/plan/courses.csv').write_text('course_id,name_ar,credits,category,review_status,source_ref,prerequisite_coverage_complete\n0142339,قواعد البيانات المتقدمة,3,major_elective,verified,project_confirmed,true\n',encoding='utf-8')
        (self.root/'data/plan/prerequisites.csv').write_text('course_id,required_course_id,review_status,source_ref\n0142339,0142251,verified,project_confirmed\n',encoding='utf-8')
        (self.root/'data/plan/academic_rules.json').write_text(json.dumps({'course_specific_registration_conditions':{},'credit_and_approval_conditions':{'course_ids':['0142451'],'minimum_completed_passed_credit_hours':90,'department_approval_required':True}}))
        pdf=self.root/'data/knowledge/raw'/f'{CID}.pdf'
        d=fitz.open();p=d.new_page()
        y=40
        sections=[
            ('01 Identity and source provenance','Generated identification not for search.'),
            ('02 Course description','PostgreSQL and relational database query optimization uses B tree indexes and query plans.'),
            ('03 Learning outcomes','Students examine execution plans, optimize queries, and explain normalization trade-offs.'),
            ('04 Topic progression','Week two includes indexing, EXPLAIN ANALYZE, and join strategy optimization practice.'),
            ('05 Assessment snapshot','DO NOT INDEX exam percentages or grading policies.'),
            ('06 Practical tasks and activities','Students tune queries against a synthetic dataset and measure speed.'),
            ('07 References and learning resources','PostgreSQL EXPLAIN reference manual and query planner notes.'),
            ('08 Core alignment and usage notes','Private eligibility rule and department approval not for retrieval.'),
        ]
        for heading,body in sections:
            p.insert_text((40,y),heading,fontsize=10);y+=24
            p.insert_text((40,y),body,fontsize=9);y+=38
        d.save(str(pdf));d.close()
        h=hashlib.sha256(pdf.read_bytes()).hexdigest()
        s='a'*64
        self.meta={
            'canonical_course_id':CID,'course_name_ar':'قواعد البيانات المتقدمة','catalog_category':'major_elective','credit_hours':3,'canonical_plan':'2023/2024',
            'source':{'source_type':'user_supplied_university_branded_PDF','original_filename':'source.pdf','original_course_id':CID,'sha256':s,'source_study_plan_as_printed':'2023/2024'},
            'original_source':{'sha256':s},
            'project_adaptation':{'active_pdf_sha256':h,'ingestion_approved':False,'not_official_syllabus':True},
            'pdf_sha256':h,
            'prerequisite_alignment':{'canonical_required_course_ids':['0142251']},
            'core_rules_only':{'direct_prerequisite_course_ids':['0142251']},
            'source_alignment':{'source_to_catalog_equivalence_established':True},
            'review_approval':{'approved':False},
            'ingestion_approved':False,
            'rag_sections':[{'section_id':f'{i:02d}','section_name':'test','source_file':'source.pdf','source_pages':[1], 'original_source_sha256':s,'retrieval_allowed':False} for i in range(1,9)]
        }
        self.save()

    def save(self):
        (self.root/'data/knowledge/metadata'/f'{CID}.json').write_text(json.dumps(self.meta,ensure_ascii=False),encoding='utf-8')

    def approve(self):
        self.meta['project_adaptation']['ingestion_approved']=True
        self.meta['ingestion_approved']=True
        self.meta['review_approval']={'approved':True,'reviewer':'Fixture reviewer','approved_at':'2026-11-26','note':'Verified synthetic fixture; not an actual university source'}
        for n in [2,3,4,6,7]:self.meta['rag_sections'][n-1]['retrieval_allowed']=True
        self.save()

    def test_manifest_exports_do_not_approve(self):
        report=audit_corpus(self.root)
        out=self.root/'audit.json'
        manifest=self.root/'manifest.csv'
        discrepancies=self.root/'discrepancies.csv'
        write_audit_files(report,json_out=out,manifest_out=manifest,discrepancies_out=discrepancies)
        self.assertTrue(out.is_file() and manifest.is_file() and discrepancies.is_file())
        self.assertIn('0142339',manifest.read_text(encoding='utf-8-sig'))
        self.assertEqual(audit_corpus(self.root)['approved_for_index'],0)

    def test_unapproved_is_not_indexed(self):
        self.assertEqual(audit_corpus(self.root)['approved_for_index'],0)
        result=build_corpus(self.root)
        self.assertEqual(result['chunks'],[])
        self.assertEqual(result['approved_courses'],[])

    def test_approved_sections_only(self):
        self.approve()
        audit=audit_corpus(self.root)
        self.assertEqual(audit['approved_for_index'],1,audit)
        idx=build_corpus(self.root)
        self.assertTrue(idx['chunks'])
        self.assertEqual(set(x['section_id'] for x in idx['chunks']),{'02','03','04','06','07'})
        self.assertNotIn('Private eligibility rule',' '.join(x['text'] for x in idx['chunks']))
        self.assertNotIn('DO NOT INDEX',' '.join(x['text'] for x in idx['chunks']))
        self.assertTrue(all(x['source_pages']==[1] for x in idx['chunks']))
        outfile=self.root/'index.json';outfile.write_text(json.dumps(idx))
        result=retrieve_syllabus(CID,'What about index query optimization?',index_path=outfile)
        self.assertEqual(result['status'],'evidence_only')
        self.assertTrue(result['evidence'])
        self.assertEqual(result['course_id'],CID)

    def test_structured_arabic_text_preserves_right_to_left(self):
        self.approve()
        self.meta['weekly_topics']=[{
            'week':2, 'topic_ar':'الاستعلامات المتقدمة وتحسين قواعد البيانات والفهارس',
            'source_pages':[1], 'source_file':'source.pdf'}]
        self.save()
        idx=build_corpus(self.root)
        target=[c for c in idx['chunks'] if c['section_id']=='04']
        self.assertTrue(target)
        self.assertIn('الاستعلامات المتقدمة',target[0]['text'])
        self.assertEqual(target[0]['extraction_method'],'structured_source_review_metadata')

    def test_hash_mismatch_blocks_corpus(self):
        self.approve()
        self.meta['project_adaptation']['active_pdf_sha256']='0'*64;self.meta['pdf_sha256']='0'*64;self.save()
        self.assertEqual(audit_corpus(self.root)['approved_for_index'],0)
        self.assertEqual(build_corpus(self.root)['chunks'],[])

    def test_source_identity_conflict_blocks(self):
        self.approve()
        self.meta['source']['original_course_id']='9999999'
        self.meta['source_alignment']['source_to_catalog_equivalence_established']=False
        self.save()
        self.assertFalse(audit_corpus(self.root)['courses'][0]['approved_for_index'])

    def test_generated_source_rejected_even_with_approval(self):
        self.approve()
        self.meta['source']['source_type']='project_generated_no_official_source'
        self.save()
        self.assertEqual(audit_corpus(self.root)['approved_for_index'],0)

    def test_protected_sections_block_index(self):
        self.approve()
        self.meta['rag_sections'][0]['retrieval_allowed']=True;self.save()
        self.assertEqual(audit_corpus(self.root)['approved_for_index'],0)

    def test_wrong_prerequisite_block_index(self):
        self.approve()
        self.meta['prerequisite_alignment']['canonical_required_course_ids']=[];self.save()
        self.assertEqual(audit_corpus(self.root)['approved_for_index'],0)

    def test_core_only_questions(self):
        self.assertTrue(is_core_question('ما هي متطلبات التسجيل؟'))
        self.assertTrue(is_core_question('Can I enroll in this course?'))
        self.assertFalse(is_core_question('What image processing topics are discussed?'))
        self.assertEqual(retrieve_syllabus(CID,'Can I enroll?',index_path=self.root/'missing.json')['status'],'core_only')

    def test_retriever_course_filter_and_ambiguity(self):
        r=Retriever([{'chunk_id':'one','course_id':'0142339','section_id':'02','text':'Indexing query optimizer PostgreSQL database','source_file':'test.pdf','source_pages':[1],'source_line_ranges':[],'original_source_sha256':'a'*64,'active_pdf_sha256':'b'*64,'active_pdf_page':1},
                     {'chunk_id':'two','course_id':'0142338','section_id':'02','text':'Indexing query optimizer PostgreSQL database','source_file':'test.pdf','source_pages':[1],'source_line_ranges':[],'original_source_sha256':'a'*64,'active_pdf_sha256':'b'*64,'active_pdf_page':1}])
        self.assertEqual([x.chunk_id for x in r.retrieve('0142339','PostgreSQL query')],['one'])
        self.assertEqual(r.retrieve('0142339','unrelated biochemistry'),[])
        self.assertEqual(tokenize('الْإحصاء ١٢'),'الاحصاء 12'.split())

if __name__=='__main__':unittest.main()
