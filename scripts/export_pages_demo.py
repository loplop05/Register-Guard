"""Export public, single-course Core results for the static GitHub Pages demo."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.api.app import check_courses, get_catalog
from src.api.schemas import EligibilityRequest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output", type=Path,
        default=Path(__file__).resolve().parents[1] / "frontend/public/demo",
    )
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)

    catalog = get_catalog().model_dump(mode="json")
    results = {}
    for course in catalog["courses"]:
        course_id = course["course_id"]
        response = check_courses(EligibilityRequest(
            completed_course_ids=[], desired_course_ids=[course_id], message="",
        )).model_dump(mode="json")
        if len(response["checks"]) != 1 or response["checks"][0]["course_id"] != course_id:
            raise RuntimeError(f"Core returned an incomplete demo result for {course_id}")
        results[course_id] = response

    snapshot = {"schema": "registerguard_pages_demo_v1", "results": results}
    for name, value in (("catalog.json", catalog), ("eligibility.json", snapshot)):
        (output / name).write_text(
            json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n",
            encoding="utf-8",
        )
    print(f"Exported {len(results)} public Core demo results to {output}")


if __name__ == "__main__":
    main()
