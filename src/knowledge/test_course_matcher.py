"""Permanent RG-07 regression tests. Run from repository root:

    python -m unittest src.knowledge.test_course_matcher -v

No network, model, RAG, or third-party test dependency required.
Keep this file under Khaled-owned src/knowledge/, not team-owned tests/.
"""

from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from src.knowledge.course_matcher import match_course


ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "data" / "plan" / "courses.csv"


class CourseMatcherTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with CATALOG.open(encoding="utf-8-sig", newline="") as f:
            cls.rows = list(csv.DictReader(f))

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.directory = Path(self.temp_dir.name)

    def file(self, filename: str, contents: str) -> Path:
        path = self.directory / filename
        path.write_text(contents, encoding="utf-8")
        return path

    def test_catalog_count_and_course_ids(self) -> None:
        self.assertEqual(len(self.rows), 61)
        self.assertEqual(len({row["course_id"] for row in self.rows}), 61)
        self.assertTrue(all(len(row["course_id"]) == 7 for row in self.rows))

    def test_all_61_course_ids_match(self) -> None:
        for row in self.rows:
            with self.subTest(course_id=row["course_id"]):
                result = match_course(row["course_id"])
                self.assertEqual(result["status"], "matched")
                self.assertEqual(result["course_id"], row["course_id"])
                self.assertEqual(result["match_type"], "course_id")
                self.assertTrue(result["source_ref"])

    def test_all_61_arabic_names_match(self) -> None:
        for row in self.rows:
            with self.subTest(name=row["name_ar"]):
                result = match_course(row["name_ar"])
                self.assertEqual(result["status"], "matched")
                self.assertEqual(result["course_id"], row["course_id"])
                self.assertTrue(result["source_ref"])

    def test_arabic_name_normalization(self) -> None:
        for name in ("التعلم الالي", " التَّعَلُّم الآلِي "):
            with self.subTest(name=name):
                self.assertEqual(match_course(name)["course_id"], "0142232")
        self.assertEqual(match_course("مبادئ   البرمجة")["course_id"], "0112120")

    def test_arabic_and_persian_digits(self) -> None:
        for value in ("٠١٤٢٢٣٢", "۰۱۴۲۲۳۲"):
            with self.subTest(value=value):
                self.assertEqual(match_course(value)["course_id"], "0142232")

    def test_unrecognized_values_fail_closed(self) -> None:
        for query in ("", "   ", "9999999", "0142232x", "تعلم آلي", "بدي أسجل التعلم الآلي"):
            with self.subTest(query=query):
                result = match_course(query)
                self.assertEqual((result["status"], result["course_id"]), ("not_found", None))
                self.assertEqual(result["candidates"], [])

    def test_non_string_input_is_rejected(self) -> None:
        for value in (None, 142232, ["0142232"]):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    match_course(value)  # type: ignore[arg-type]

    def test_reviewed_alias_matches(self) -> None:
        aliases = self.file("aliases.csv", "alias,course_id,language,review_status,source_ref\nML,0142232,en,verified,test_source\n")
        result = match_course("ml", aliases_path=aliases)
        self.assertEqual((result["status"], result["course_id"], result["match_type"]),
                         ("matched", "0142232", "alias"))
        self.assertEqual(result["source_ref"], "test_source")

    def test_unreviewed_alias_does_not_match(self) -> None:
        aliases = self.file("aliases.csv", "alias,course_id,language,review_status,source_ref\nDL,0142442,en,needs_review,test_source\n")
        self.assertEqual(match_course("DL", aliases_path=aliases)["status"], "not_found")

    def test_alias_ambiguity_lists_both_course_ids(self) -> None:
        aliases = self.file("aliases.csv", "alias,course_id,language,review_status,source_ref\nAI,0142231,en,verified,test\nAI,0142232,en,verified,test\n")
        result = match_course("AI", aliases_path=aliases)
        self.assertEqual(result["status"], "ambiguous")
        self.assertIsNone(result["course_id"])
        self.assertEqual({c["course_id"] for c in result["candidates"]}, {"0142231", "0142232"})

    def test_alias_conflicting_with_official_name_is_ambiguous(self) -> None:
        aliases = self.file("aliases.csv", "alias,course_id,language,review_status,source_ref\nالتعلم الآلي,0142231,ar,verified,test\n")
        result = match_course("التعلم الآلي", aliases_path=aliases)
        self.assertEqual(result["status"], "ambiguous")
        self.assertEqual(len(result["candidates"]), 2)

    def test_duplicate_alias_for_same_id_does_not_create_ambiguity(self) -> None:
        aliases = self.file("aliases.csv", "alias,course_id,language,review_status,source_ref\nML,0142232,en,verified,a\nml,0142232,en,verified,b\n")
        result = match_course("ML", aliases_path=aliases)
        self.assertEqual((result["status"], result["course_id"]), ("matched", "0142232"))

    def test_missing_catalog_source_ref_rejected(self) -> None:
        catalog = self.file("catalog.csv", "course_id,name_ar,review_status,source_ref\n0142232,Test Course,verified,\n")
        with self.assertRaisesRegex(ValueError, "source_ref"):
            match_course("0142232", catalog_path=catalog)

    def test_whitespace_only_catalog_source_ref_rejected(self) -> None:
        catalog = self.file("catalog.csv", 'course_id,name_ar,review_status,source_ref\n0142232,Test Course,verified,"   "\n')
        with self.assertRaisesRegex(ValueError, "source_ref"):
            match_course("0142232", catalog_path=catalog)

    def test_missing_alias_source_ref_rejected(self) -> None:
        aliases = self.file("aliases.csv", "alias,course_id,language,review_status,source_ref\nML,0142232,en,verified,\n")
        with self.assertRaisesRegex(ValueError, "source_ref"):
            match_course("ML", aliases_path=aliases)

    def test_alias_unknown_course_rejected(self) -> None:
        aliases = self.file("aliases.csv", "alias,course_id,language,review_status,source_ref\nABC,9999999,en,verified,test\n")
        with self.assertRaisesRegex(ValueError, "unknown course ID"):
            match_course("ABC", aliases_path=aliases)

    def test_alias_cannot_redefine_other_course_id(self) -> None:
        aliases = self.file("aliases.csv", "alias,course_id,language,review_status,source_ref\n0142232,0142231,en,verified,test\n")
        with self.assertRaisesRegex(ValueError, "conflicts with canonical course ID"):
            match_course("0142232", aliases_path=aliases)

    def test_alias_required_columns(self) -> None:
        aliases = self.file("aliases.csv", "alias,course_id,review_status,source_ref\nML,0142232,verified,test\n")
        with self.assertRaises(ValueError):
            match_course("ML", aliases_path=aliases)

    def test_catalog_missing_required_column(self) -> None:
        catalog = self.file("catalog.csv", "course_id,name_ar,review_status\n0142232,Test Course,verified\n")
        with self.assertRaises(ValueError):
            match_course("0142232", catalog_path=catalog)

    def test_catalog_duplicate_header_rejected(self) -> None:
        catalog = self.file("catalog.csv", "course_id,name_ar,review_status,source_ref,source_ref\n0142232,Test Course,verified,test,test\n")
        with self.assertRaises(ValueError):
            match_course("0142232", catalog_path=catalog)

    def test_catalog_duplicate_id_rejected(self) -> None:
        catalog = self.file("catalog.csv", "course_id,name_ar,review_status,source_ref\n0142232,Test Course,verified,test\n0142232,Other Course,verified,test\n")
        with self.assertRaisesRegex(ValueError, "Duplicate catalog course ID"):
            match_course("0142232", catalog_path=catalog)

    def test_catalog_invalid_id_rejected(self) -> None:
        catalog = self.file("catalog.csv", "course_id,name_ar,review_status,source_ref\n123,Test Course,verified,test\n")
        with self.assertRaisesRegex(ValueError, "Invalid catalog course ID"):
            match_course("123", catalog_path=catalog)

    def test_malformed_csv_row_rejected(self) -> None:
        catalog = self.file("catalog.csv", "course_id,name_ar,review_status,source_ref\n0142232,Test Course,verified\n")
        with self.assertRaisesRegex(ValueError, "Malformed CSV row"):
            match_course("0142232", catalog_path=catalog)

    def test_unreviewed_course_rejected_by_id_and_name(self) -> None:
        catalog = self.file("catalog.csv", "course_id,name_ar,review_status,source_ref\n0142232,Test Course,needs_review,test\n")
        for ref in ("0142232", "Test Course"):
            with self.subTest(ref=ref):
                self.assertEqual(match_course(ref, catalog_path=catalog)["status"], "not_found")

    def test_unknown_review_status_rejected(self) -> None:
        catalog = self.file("catalog.csv", "course_id,name_ar,review_status,source_ref\n0142232,Test Course,approved,test\n")
        with self.assertRaisesRegex(ValueError, "review_status"):
            match_course("0142232", catalog_path=catalog)

    def test_explicit_missing_alias_file_rejected(self) -> None:
        with self.assertRaises(FileNotFoundError):
            match_course("0142232", aliases_path=self.directory / "not_here.csv")

    def test_empty_alias_csv_accepted(self) -> None:
        aliases = self.file("aliases.csv", "alias,course_id,language,review_status,source_ref\n")
        result = match_course("0142232", aliases_path=aliases)
        self.assertEqual((result["status"], result["course_id"]), ("matched", "0142232"))

    def test_default_aliases_cover_all_61_courses_and_match(self) -> None:
        alias_file = ROOT / "data" / "plan" / "course_aliases.csv"
        with alias_file.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertTrue(rows, "The reviewed alias file should not be empty")
        self.assertEqual({r["course_id"] for r in rows}, {r["course_id"] for r in self.rows})
        for row in rows:
            with self.subTest(alias=row["alias"], course_id=row["course_id"]):
                self.assertEqual(row["review_status"], "verified")
                self.assertTrue(row["source_ref"].strip())
                match = match_course(row["alias"])
                self.assertEqual(match["status"], "matched")
                self.assertEqual(match["course_id"], row["course_id"])

    def test_custom_catalog_does_not_load_unrelated_default_aliases(self) -> None:
        catalog = self.file("catalog.csv", "course_id,name_ar,review_status,source_ref\n0142232,Test Course,verified,test\n")
        result = match_course("ML", catalog_path=catalog)
        self.assertEqual(result["status"], "not_found")
        self.assertEqual(match_course("Test Course", catalog_path=catalog)["course_id"], "0142232")

    def test_custom_catalog_with_explicit_alias_csv(self) -> None:
        catalog = self.file("catalog.csv", "course_id,name_ar,review_status,source_ref\n0142232,Test Course,verified,test\n")
        aliases = self.file("aliases.csv", "alias,course_id,language,review_status,source_ref\nML,0142232,en,verified,test\n")
        result = match_course("ML", catalog_path=catalog, aliases_path=aliases)
        self.assertEqual((result["status"], result["course_id"]), ("matched", "0142232"))


if __name__ == "__main__":
    unittest.main()
