"""Regression checks for read-only, fail-closed legacy RG08 metadata diagnostics."""
from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from src.knowledge.rg08_audit import audit_corpus

CID = "0142339"


class AuditCompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "data/plan").mkdir(parents=True)
        (self.root / "data/knowledge/metadata").mkdir(parents=True)
        (self.root / "data/knowledge/raw").mkdir(parents=True)
        (self.root / "data/plan/courses.csv").write_text(
            "course_id,name_ar,credits,category,review_status,source_ref,prerequisite_coverage_complete\n"
            "0142339,قواعد البيانات المتقدمة,3,major_elective,verified,fixture,true\n",
            encoding="utf-8",
        )
        (self.root / "data/plan/prerequisites.csv").write_text(
            "course_id,required_course_id,review_status,source_ref\n"
            "0142339,0142251,verified,fixture\n", encoding="utf-8",
        )
        (self.root / "data/plan/academic_rules.json").write_text(
            json.dumps({"credit_and_approval_conditions": {"course_ids": []}}),
            encoding="utf-8",
        )
        self.pdf = self.root / "data/knowledge/raw/0142339.pdf"
        self.pdf.write_bytes(b"Synthetic PDF stand-in (sha256 only)")
        self.sha = hashlib.sha256(self.pdf.read_bytes()).hexdigest()
        source_sha = "a" * 64
        self.meta = {
            "canonical_course_id": CID,
            "course_name_ar": "قواعد البيانات المتقدمة",
            "catalog_category": "major_elective",
            "credit_hours": 3,
            "canonical_plan": "2023/2024",
            "source": {"source_type": "university_syllabus", "sha256": source_sha,
                       "original_course_id": CID, "original_filename": "source.pdf"},
            "original_source": {"sha256": source_sha},
            "project_adaptation": {"active_pdf_sha256": self.sha,
                                   "ingestion_approved": False,
                                   "not_official_syllabus": True},
            "pdf_sha256": self.sha,
            "prerequisite_alignment": {"canonical_required_course_ids": ["0142251"]},
            "core_rules_only": {"direct_prerequisite_course_ids": ["0142251"]},
            "source_alignment": {"source_to_catalog_equivalence_established": True},
            "rag_sections": [{"section_id": f"{i:02d}", "retrieval_allowed": False}
                             for i in range(1, 9)],
            "ingestion_approved": False,
        }

    def report_row(self):
        path = self.root / "data/knowledge/metadata/0142339.json"
        path.write_text(json.dumps(self.meta, ensure_ascii=False), encoding="utf-8")
        report = audit_corpus(self.root)
        self.assertEqual(report["catalog_total"], 1)
        self.assertEqual(report["metadata_records"], 1)
        self.assertEqual(report["approved_for_index"], 0)
        return report["courses"][0]

    def test_valid_active_hash_but_unapproved(self):
        row = self.report_row()
        self.assertEqual(row["pdf_hash_status"], "match")
        self.assertTrue(row["active_pdf_hash_match"])
        self.assertEqual(row["actual_pdf_sha256"], self.sha)
        self.assertFalse(row["approved_for_index"])

    def test_legacy_course_id_is_recognized_but_never_approved(self):
        self.meta["course_id"] = self.meta.pop("canonical_course_id")
        row = self.report_row()
        self.assertEqual(row["course_id"], CID)
        self.assertTrue(row["legacy_metadata_schema"])
        self.assertIn("legacy_metadata_schema_needs_review", row["problems"])
        self.assertNotIn("invalid_metadata:metadata_id_filename_mismatch", row["problems"])
        self.assertFalse(row["approved_for_index"])

    def test_legacy_canonical_field_variants_only_report_not_approve(self):
        self.meta["canonical_course_name_ar"] = self.meta.pop("course_name_ar")
        self.meta["canonical_course_category"] = self.meta.pop("catalog_category")
        self.meta["credits"] = self.meta.pop("credit_hours")
        self.meta.pop("project_adaptation")
        self.meta.pop("pdf_sha256")
        row = self.report_row()
        self.assertEqual(row["pdf_hash_status"], "unrecorded_legacy_or_missing")
        self.assertIn("legacy_metadata_schema_needs_review", row["problems"])
        self.assertIn("active_pdf_hash_not_recorded", row["problems"])
        self.assertIn("root_pdf_hash_not_recorded", row["problems"])
        self.assertNotIn("catalog_name_mismatch", row["problems"])
        self.assertNotIn("catalog_category_mismatch", row["problems"])
        self.assertNotIn("catalog_credits_mismatch", row["problems"])
        self.assertFalse(row["approved_for_index"])

    def test_recorded_hash_mismatch_is_explicitly_blocking(self):
        self.meta["project_adaptation"]["active_pdf_sha256"] = "b" * 64
        row = self.report_row()
        self.assertEqual(row["pdf_hash_status"], "recorded_mismatch")
        self.assertIn("active_pdf_hash_mismatch", row["problems"])
        self.assertFalse(row["approved_for_index"])

    def test_legacy_section_names_do_not_count_as_approved(self):
        self.meta["rag_sections"] = [{"id": f"{i:02d}", "allow": i in (2, 3)}
                                     for i in range(1, 9)]
        row = self.report_row()
        self.assertTrue(row["legacy_metadata_schema"])
        self.assertEqual(row["section_flags_enabled"], [])
        self.assertFalse(row["approved_for_index"])

    def test_missing_pdf_stays_blocked(self):
        self.pdf.unlink()
        row = self.report_row()
        self.assertEqual(row["pdf_hash_status"], "missing_pdf")
        self.assertIn("active_pdf_missing", row["problems"])
        self.assertFalse(row["approved_for_index"])


if __name__ == "__main__":
    unittest.main()
