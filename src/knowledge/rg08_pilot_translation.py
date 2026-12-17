"""Arabic project renderings bound to exact verified pilot excerpts."""
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

_PATH = Path(__file__).resolve().parents[2] / "data/knowledge/metadata/rg08_pilot_arabic_renderings.json"
_PROJECT_PATH = _PATH.with_name("rg08_project_arabic_renderings.json")


@lru_cache(maxsize=2)
def _registry(raw: bytes):
    return json.loads(raw)


def arabic_rendering(item):
    try:
        course = item["course_id"]
        if course == "0114150":
            record = _registry(_PATH.read_bytes())
        else:
            record = _registry(_PROJECT_PATH.read_bytes())["courses"].get(course)
        if record is None:
            return None
        if (record["course_id"] != item["course_id"]
                or item["active_pdf_sha256"] != record["active_pdf_sha256"]
                or item["original_source_sha256"] not in (None, record["original_source_sha256"])):
            return None
        digest = sha256(" ".join(item["quote"].split()).encode()).hexdigest()
        return record["sections"].get(item["section_id"], {}).get(digest)
    except (OSError, ValueError, KeyError, TypeError):
        return None
