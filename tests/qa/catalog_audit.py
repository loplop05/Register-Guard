"""Read-only structural audit. Source support requires a human review."""
import csv
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def rows(name):
    with (ROOT / 'data/plan' / name).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def audit():
    courses = rows('courses.csv')
    edges = rows('prerequisites.csv')
    names = rows('course_names_en.csv')
    aliases = rows('course_aliases.csv')
    ids = Counter(c['course_id'] for c in courses)
    pairs = Counter((e['course_id'], e['required_course_id']) for e in edges)
    issues = []
    valid_id = lambda value: bool(re.fullmatch(r'[0-9]{7}', value))
    for cid, count in ids.items():
        if not valid_id(cid) or count != 1:
            issues.append(f'Invalid or duplicate course ID {cid}')
    for c in courses:
        if not all(c.get(key, '').strip() for key in ('name_ar', 'category', 'source_ref')):
            issues.append(f'Missing course fields {c["course_id"]}')
        if c.get('category') not in {'university_required', 'university_elective', 'college_required',
                                     'major_required', 'major_family_required', 'supporting_required', 'major_elective', 'remedial'}:
            issues.append(f'Unknown category {c["course_id"]}')
    for (cid, required), count in pairs.items():
        if cid not in ids or not valid_id(required) or cid == required or count != 1:
            issues.append(f'Invalid or duplicate relationship {cid} <- {required}')
    for e in edges:
        if not e.get('source_ref', '').strip():
            issues.append(f'Missing relationship source {e["course_id"]}')
    name_ids = Counter(n['course_id'] for n in names)
    for cid in ids:
        if name_ids[cid] != 1:
            issues.append(f'English label count {cid}: {name_ids[cid]}')
    for name in names:
        if name['course_id'] not in ids or not name.get('name_en', '').strip():
            issues.append(f'Invalid English label {name["course_id"]}')
    for alias in aliases:
        if alias['course_id'] not in ids or not alias.get('alias', '').strip():
            issues.append(f'Invalid alias for {alias["course_id"]}')
    alias_targets = {}
    for alias in aliases:
        alias_targets.setdefault((alias['language'], alias['alias'].strip().casefold()), set()).add(alias['course_id'])
    ambiguous_aliases = sum(len(targets) > 1 for targets in alias_targets.values())
    external = sorted({required for _, required in pairs if required not in ids})
    # Prioritize special rules and the known 0142433 relationship for review.
    priority = ['0142433', '0420101', '0142490', '0142491', '0142492', '0142451', '0142453']
    selected = list(dict.fromkeys(priority + sorted(ids)))[:20]
    sample = [{
        'course_id': cid,
        'course_source': next((c['source_ref'] for c in courses if c['course_id'] == cid), None),
        'relationship_sources': [e['source_ref'] for e in edges if e['course_id'] == cid],
        'source_support': 'BLOCKED',
        'reason': 'Independent source comparison and reviewer sign-off required',
    } for cid in selected]
    return {'course_count': len(courses), 'relationship_count': len(edges), 'issues': issues,
            'ambiguous_alias_count': ambiguous_aliases,
            'external_prerequisite_ids': external, 'review_sample': sample}
