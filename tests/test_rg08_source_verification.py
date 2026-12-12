from src.knowledge.rg08_source_verification import _official_plan_comparison


def test_official_2024_25_comparison_preserves_plan_version_and_title_uncertainty():
    assert _official_plan_comparison("0420101", "العلوم العسكرية") == "exact_id_and_arabic_title_match_2024_25"
    assert _official_plan_comparison("0420142", "الحضارة الإنسانية") == "same_id_arabic_orthographic_variant_review"
    assert _official_plan_comparison("0420001", "اللغة العربية الاستدراكية") == "not_listed_in_official_2024_25_ai_plan"
    assert _official_plan_comparison("0142314", "بحوث العمليات") == "different_plan_version_and_technical_course_ids_changed"
