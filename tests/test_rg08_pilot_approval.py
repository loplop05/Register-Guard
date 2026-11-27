"""RG-08 isolated local-pilot approval tests; never edit the real repository metadata."""
from __future__ import annotations
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.knowledge import rg08_pilot_approval as pilot
from src.knowledge.rg08_audit import audit_corpus
from src.knowledge.rg08_corpus import build_corpus
from src.knowledge.rg08_service import retrieve_syllabus

REAL_PDF = Path(__file__).resolve().parents[1] / 'data/knowledge/raw/0114150.pdf'


@unittest.skipUnless(REAL_PDF.is_file(), 'Pilot PDF 0114150.pdf not available in test repository')
class PilotApprovalTests(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.TemporaryDirectory(prefix='rg08_pilot_')
        self.addCleanup(self.work.cleanup)
        self.root = Path(self.work.name)/'Register-Guard'
        (self.root/'.git').mkdir(parents=True)
        for p in ('data/plan','data/knowledge/metadata/alignment_reviews','data/knowledge/raw'):
            (self.root/p).mkdir(parents=True)
        (self.root/'data/plan/courses.csv').write_text(
            'course_id,name_ar,credits,category,review_status,source_ref,prerequisite_coverage_complete\n'
            '0114150,مهارات الاتصال وأخلاقيات المهنة,3,college_required,verified,project_review,true\n',encoding='utf-8')
        (self.root/'data/plan/prerequisites.csv').write_text(
            'course_id,required_course_id,review_status,source_ref\n0114150,0125130,verified,project_review\n',encoding='utf-8')
        (self.root/'data/plan/academic_rules.json').write_text(json.dumps(
            {'credit_and_approval_conditions':{'course_ids':['0142451','0142453'],
              'minimum_completed_passed_credit_hours':90,'department_approval_required':True},
             'course_specific_registration_conditions':{}}))
        shutil.copyfile(REAL_PDF,self.root/pilot.PDF_REL)
        (self.root/pilot.REVIEW_SOURCE_REL).write_text('Historical local course source review',encoding='utf-8')
        self.meta = {
            'canonical_course_id':pilot.COURSE_ID,'course_id':pilot.COURSE_ID,
            'course_name_ar':'مهارات الاتصال وأخلاقيات المهنة','credit_hours':3,
            'catalog_category':'college_required','canonical_plan':'2023/2024',
            'source':{'source_type':'user_supplied_university_branded_course_plan',
                'original_filename':pilot.ORIGINAL_FILENAME,'original_course_id':pilot.COURSE_ID,
                'sha256':pilot.ORIGINAL_SHA256,'source_study_plan_as_printed':None},
            'original_source':{'sha256':pilot.ORIGINAL_SHA256},
            'project_adaptation':{'active_pdf_sha256':pilot.ACTIVE_SHA256,
                'not_official_syllabus':True,'ingestion_approved':False,
                'adaptation_status':'source_content_adapted_pending_final_human_review'},
            'pdf_sha256':pilot.ACTIVE_SHA256,
            'prerequisite_alignment':{'canonical_required_course_ids':['0125130']},
            'core_rules_only':{'direct_prerequisite_course_ids':['0125130']},
            'source_alignment':{'source_original_program':'Software Engineering'},
            'rag_sections':[{'section_id':f'{i:02d}','source_file':pilot.ORIGINAL_FILENAME,
                'source_pages':([1] if i not in (4,6,8) else [3,4,5] if i==4 else [2,3,4] if i==6 else []),
                'original_source_sha256':pilot.ORIGINAL_SHA256,
                'retrieval_allowed':f'{i:02d}' in pilot.ALLOWED}
                for i in range(1,9)],
            'review_status':'source_content_transcribed_prerequisite_aligned_pending_final_human_review',
            'ingestion_approved':False,
        }
        self.meta_path = self.root/pilot.META_REL
        self.meta_path.write_text(json.dumps(self.meta,ensure_ascii=False,indent=2),encoding='utf-8')
        self.original_bytes = self.meta_path.read_bytes()
        self.original_pdf = (self.root/pilot.PDF_REL).read_bytes()
        self.git_mock = patch.object(pilot,'_run_git',side_effect=self.git_reader)
        self.git_mock.start()
        self.addCleanup(self.git_mock.stop)

    def git_reader(self,root,*args):
        if args == ('branch','--show-current'):
            return (pilot.BRANCH+'\n').encode()
        if args == ('diff','--name-only','HEAD','--',pilot.META_REL.as_posix()):
            return b'' if self.meta_path.read_bytes() == self.original_bytes else pilot.META_REL.as_posix().encode()
        if args == ('show',f'HEAD:{pilot.PDF_REL.as_posix()}'):
            return self.original_pdf
        raise AssertionError('unexpected git call '+repr(args))

    def test_readonly_preflight_and_no_autoconfirm(self):
        pilot.check(self.root,None)
        self.assertEqual(self.meta_path.read_bytes(),self.original_bytes)
        self.assertFalse((self.root/pilot.REVIEW_REL).exists())
        self.assertFalse(audit_corpus(self.root)['courses'][0]['approved_for_index'])

    def test_approve_is_narrow_and_backup_created(self):
        pilot.approve(self.root,'Reviewer — test fixture',None)
        m=json.loads(self.meta_path.read_text(encoding='utf-8'))
        self.assertTrue(m['review_approval']['approved'])
        self.assertTrue(m['ingestion_approved'])
        self.assertEqual(m['source'],self.meta['source'])
        self.assertEqual(m['original_source'],self.meta['original_source'])
        self.assertEqual(m['prerequisite_alignment'],self.meta['prerequisite_alignment'])
        self.assertEqual(m['core_rules_only'],self.meta['core_rules_only'])
        self.assertEqual(m['rag_sections'],self.meta['rag_sections'])
        self.assertTrue((self.root/pilot.REVIEW_REL).exists())
        self.assertEqual(audit_corpus(self.root)['approved_for_index'],1)
        dirs=list((self.root.parent/'RG08_Backups').glob('pilot_0114150_*'))
        self.assertEqual(len(dirs),1)
        self.assertEqual((dirs[0]/'0114150.json.before-approval').read_bytes(),self.original_bytes)

    def test_build_index_and_fail_closed_questions(self):
        pilot.approve(self.root,'Fixture reviewer',None)
        pilot.build(self.root,None)
        pilot.verify(self.root,None)
        ix=self.root.parent/'RG08_Backups'/pilot.INDEX_NAME
        d=json.loads(ix.read_text(encoding='utf-8'))
        self.assertEqual(d['approved_courses'],[pilot.COURSE_ID])
        self.assertTrue(len(d['chunks'])>0)
        self.assertTrue(all(x['section_id'] not in pilot.BLOCKED for x in d['chunks']))
        self.assertEqual(retrieve_syllabus(pilot.COURSE_ID,'Can I register for this course?',index_path=ix)['status'],'core_only')
        self.assertEqual(retrieve_syllabus('0142453','What does this course cover?',index_path=ix)['status'],'no_approved_source')

    def test_missing_unofficial_label_refuses(self):
        m=dict(self.meta)
        m['project_adaptation']=dict(m['project_adaptation'],not_official_syllabus=False)
        self.meta_path.write_text(json.dumps(m,ensure_ascii=False),encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'uncommitted changes|unofficial'):
            pilot.approve(self.root,'Reviewer',None)
        self.assertFalse((self.root/pilot.REVIEW_REL).exists())

    def test_tampered_active_pdf_refuses(self):
        (self.root/pilot.PDF_REL).write_bytes(self.original_pdf+b'ALTERED')
        with self.assertRaisesRegex(ValueError,'hash differs'):
            pilot.approve(self.root,'Reviewer',None)
        self.assertEqual(self.meta_path.read_bytes(),self.original_bytes)

    def test_second_approval_refuses(self):
        pilot.approve(self.root,'Fixture reviewer',None)
        with self.assertRaisesRegex(ValueError,'uncommitted changes|already exists|already approved'):
            pilot.approve(self.root,'Fixture reviewer',None)


if __name__=='__main__':
    unittest.main()
