"""Safety regressions for real RG-08 PDF heading variants, no source approvals."""
import unittest

from src.knowledge.rg08_corpus import _sections_per_page


class FakePage:
    def __init__(self, text):
        self.text = text

    def get_text(self, sort=True):
        return self.text


class SectionBoundaryTests(unittest.TestCase):
    HEADINGS = """01 Identity & source provenance | metadata only - excluded from RAG
Canonical course identity
02 Course description | source p.1
Ethics, privacy and intellectual property
03 Learning outcomes | original p.2
Identify professional codes of ethics
04 Weekly topics | original source pp.3-5
Week 1 Ethics in computing
05 Assessment snapshot | source p.2; historical only
Old percentages, not current rules
06 Practical tasks & activities | original pp.2-4
Ethical case studies and student presentations
07 References & learning resources | source p.1
Ethics in Information Technology by Reynolds
08 RegisterGuard alignment & usage boundaries | Core only - excluded from RAG
Deterministic Core owns prerequisites and eligibility
"""

    def test_real_pilot_style_sections_are_not_merged(self):
        sections = _sections_per_page([FakePage(self.HEADINGS)])
        self.assertEqual(list(sections), [f"{n:02d}" for n in range(1, 9)])
        self.assertIn("case studies", " ".join(t for _, t in sections["06"]))
        self.assertNotIn("Ethics in Information Technology by Reynolds", repr(sections["06"]))
        self.assertIn("Reynolds", repr(sections["07"]))
        self.assertNotIn("Deterministic Core", repr(sections["07"]))
        self.assertIn("Deterministic Core", repr(sections["08"]))

    def test_slash_headers_are_detected(self):
        sections = _sections_per_page([FakePage(
            "01 Identity & source provenance\n"
            "02 Course description\n"
            "03 Learning outcomes\n"
            "04 Weekly topics / training schedule\n"
            "05 Assessment snapshot\n"
            "06 Practical tasks / activities\n"
            "07 References / learning resources\n"
            "08 RegisterGuard rule alignment & usage boundary\n"
        )])
        self.assertEqual(len(sections), 8)

    def test_unknown_numbered_heading_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "Unrecognized RG-08 section heading"):
            _sections_per_page([FakePage(
                "06 Practical tasks & activities\n"
                "Allowed activity\n"
                "07 Student registration eligibility\n"
                "Eligibility must not leak into activities\n"
            )])

    def test_out_of_order_section_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "Out-of-order RG-08"):
            _sections_per_page([FakePage(
                "08 RegisterGuard alignment & usage boundaries\n"
                "02 Course description\n"
            )])

    def test_numbered_weekly_table_rows_are_not_section_headers(self):
        sections = _sections_per_page([FakePage(
            "04 Weekly topics\n"
            "01 Review Java methods and two-dimensional arrays\n"
            "02 Learn how to define classes\n"
            "05 Assessment snapshot\n"
        )])
        self.assertIn("01 Review Java", repr(sections["04"]))
        self.assertIn("02 Learn how", repr(sections["04"]))

    def test_numbers_inside_text_are_not_headers(self):
        sections = _sections_per_page([FakePage(
            "02 Course description\n"
            "The dataset contains 08 examples from lectures\n"
            "Information privacy matters\n"
        )])
        self.assertEqual(list(sections), ["02"])
        self.assertIn("08 examples", repr(sections["02"]))


if __name__ == "__main__":
    unittest.main()
