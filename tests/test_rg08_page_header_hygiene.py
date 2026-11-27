"""RG08-04 v8 regression tests for project PDF page-heading contamination."""
import unittest
from pathlib import Path

from src.knowledge.rg08_corpus import (
    _chunks_from_section,
    _is_layout_artifact,
    _sections_per_page,
)


class Page:
    def __init__(self, text):
        self.text = text

    def get_text(self, sort=True):
        return self.text


class PageHeaderHygieneTests(unittest.TestCase):
    def test_pilot_page_subheaders_are_layout(self):
        for line in (
            'SOURCE-TRACED COURSE CONTENT / 0114150',
            'SOURCE-TRACED POLICIES, ACTIVITIES AND ALIGNMENT / 0114150',
            'REGISTERGUARD / RG-08 / UNIFIED SYLLABUS STANDARD V1',
        ):
            self.assertTrue(_is_layout_artifact(line))

    def test_nearby_educational_text_remains(self):
        self.assertFalse(_is_layout_artifact('The source-traced course content discusses privacy'))
        self.assertFalse(_is_layout_artifact('SOURCE-TRACED NEW EDUCATIONAL TOPIC / 0114150'))
        self.assertFalse(_is_layout_artifact('SOURCE-TRACED COURSE CONTENT / NOT_A_COURSE'))

    def test_cross_page_headers_do_not_join_previous_section(self):
        doc = [
            Page('02 Course description\nPrivacy and ethics content\n'),
            Page('REGISTERGUARD / RG-08 / UNIFIED SYLLABUS STANDARD V1\n'
                 'SOURCE-TRACED COURSE CONTENT / 0114150\n'
                 '03 Learning outcomes\nLearning to reason about professional responsibility\n'),
            Page('REGISTERGUARD / RG-08 / UNIFIED SYLLABUS STANDARD V1\n'
                 'SOURCE-TRACED POLICIES, ACTIVITIES AND ALIGNMENT / 0114150\n'
                 '05 Assessment snapshot\nHistorical grading\n'
                 '06 Practical tasks & activities\nCase studies\n'
                 '08 RegisterGuard alignment & usage boundaries\nCore policies only\n'),
        ]
        found = _sections_per_page(doc)
        self.assertEqual([t for _, t in found['02']], ['Privacy and ethics content'])
        self.assertEqual([t for _, t in found['03']], ['Learning to reason about professional responsibility'])
        self.assertEqual([t for _, t in found['06']], ['Case studies'])
        self.assertEqual([t for _, t in found['08']], ['Core policies only'])
        self.assertFalse(any('SOURCE-TRACED' in t for v in found.values() for _, t in v))

    def test_old_footer_not_reindexed(self):
        doc = [Page('02 Course description\nEducational explanation\n'
                    'REGISTERGUARD / RG-08 / 0114150 Unofficial project adaptation | 1 / 3')]
        found = _sections_per_page(doc)
        self.assertEqual([t for _, t in found['02']], ['Educational explanation'])

    def test_mixed_source_and_protected_section_kept_separate(self):
        doc = [Page('04 Weekly topics\nEthical decisions in software development\n'
                    'SOURCE-TRACED POLICIES, ACTIVITIES AND ALIGNMENT / 0114150\n'
                    '05 Assessment snapshot\nHistorical only\n'
                    '06 Practical tasks & activities\nStudent project\n'
                    '08 RegisterGuard alignment & usage boundaries\nRegistration belongs to Core')]
        found = _sections_per_page(doc)
        self.assertIn('Ethical decisions', repr(found['04']))
        self.assertNotIn('Historical only', repr(found['04']))
        self.assertNotIn('Registration belongs', repr(found['06']))

    def test_real_pilot_pdf_if_present(self):
        p = Path('data/knowledge/raw/0114150.pdf')
        if not p.is_file():
            self.skipTest('Pilot PDF not available in this test workspace')
        import pymupdf
        with pymupdf.open(p) as pdf:
            sections = _sections_per_page(pdf)
        self.assertEqual(list(sections), [f'{i:02d}' for i in range(1, 9)])
        self.assertFalse(any('SOURCE-TRACED' in t for v in sections.values() for _, t in v))
        self.assertFalse(any('REGISTERGUARD / RG-08 /' in t for v in sections.values() for _, t in v))
        self.assertTrue(any('privacy' in t.lower() for _, t in sections['02']))


if __name__ == '__main__':
    unittest.main()
