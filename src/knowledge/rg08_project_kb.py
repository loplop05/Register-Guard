"""Full-corpus project KB policy, separate from the frozen RG08 pilot.

Read the existing course profiles; no originals, human signatures, or fake
original-page citations are manufactured. Scan outputs are review artifacts,
not a deployable index. The canonical plan is read-only identity authority.
"""
from __future__ import annotations
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import unicodedata

from .rg08_corpus import _is_layout_artifact, _split_by_word_limit
from .rg08_kb_sections import MAP_PATH, split_mapped_sections, layout_line, content_scope

BASELINE = 'data/knowledge/metadata/rg08_project_kb_baseline.json'
ALLOWED = {'02', '03', '04', '06', '07'}
HEADINGS = {
    '01': r'identity|provenance',
    '02': r'course (?:description|overview)|description of (?:the )?course',
    '03': r'learning (?:outcomes?|objectives?)|educational objectives?|intended learning',
    '04': r'weekly (?:topics?|schedule|plan)|topic progression|training schedule|course topics|teaching schedule',
    '05': r'assessment|grading|evaluation snapshot',
    '06': r'practical|activities|asynchronous|tasks|lab work',
    '07': r'references?|learning resources|bibliography',
    '08': r'alignment|usage notes|retrieval boundar|core rules',
}
# RG08 standard uses two-digit section headers. Punctuation variants are OK.
NUMBERED = re.compile(r'^(?:section\s+)?(0[1-8])(?:\s*[.\-:–—)|]\s*|\s+)(.+)$', re.I)
POLICY = re.compile(r'\b(?:prerequisites?|registration|eligibility|enrol(?:l)?ment|department approval|credit hours|passed credits|grade(?:s|ing)? policy|assessment weights?|exam (?:room|date|time)|core rules?|co.requisites?)\b|(?:المتطلب(?:ات)?\s*السابق|شروط التسجيل|موافقة القسم|ساع(?:ة|ات)\s*معتمدة|الساعات\s*المعتمدة|الفصل\s+الدراسي\s+ا[لأإ]{1,2}خير|أهلية التسجيل|موعد الامتحان|قاعة الامتحان)', re.I)
PLACEHOLDER = re.compile(r'\b(?:not provided|not available|unavailable|not supplied|not stated|not specified|not documented|not confirmed|not verified|not established|no (?:official|original|verified|university.issued|source.backed)|unknown|to be (?:determined|confirmed)|instructor.defined)\b|(?:غير متوفر|غير متاح|غير محدد|لم (?:يتم|يرد|يتوفر)|لا (?:يتوفر|يوجد))', re.I)
LABEL = re.compile(r'^(?:original source|source(?=\s*:)|source (?:page|locator|reference|provenance)|generated draft|project (?:adaptation|note|profile)|registerguard\b|unofficial\b|not a university|content provenance|citation policy|retrieval policy)\b', re.I)

def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def dump(path: Path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def source_class(meta: dict) -> str:
    source = meta.get('source') or meta.get('original_source') or {}
    kind = str(source.get('source_type') or source.get('source_kind') or '').lower()
    if 'catalog_and_core_rule' in kind or 'plan_data_only' in kind:
        return 'limited_catalog_profile'
    if any(x in kind for x in ('generated', 'instructor_defined', 'no_official', 'no_syllabus', 'project_authored')):
        return 'project_authored_supplementary'
    if 'related_course' in kind:
        return 'related_course_adaptation_unverified'
    if 'university' in kind and not any(x in kind for x in ('not_full', 'unverified', 'no_university')):
        return 'university_source_adaptation'
    return 'supplied_course_information'


def normalize_metadata(meta: dict, row: dict, expected_sha: str) -> tuple[dict, list[str]]:
    """Canonical projection; preserve historical metadata without rewriting it.

    Legacy hashes and policy flags are provenance, not approvals in this mode.
    All identity aliases must agree with the catalog (not only the first one).
    """
    cid = row['course_id']
    failures = []
    if not re.fullmatch(r'[0-9]{7}', cid):
        failures.append('invalid_catalog_id')
    alias_groups = [
        (('canonical_course_id', 'course_id'), cid, 'course_id'),
        (('course_name_ar', 'canonical_course_name_ar'), row['name_ar'], 'course_name_ar'),
        (('catalog_category', 'canonical_course_category', 'course_category'), row['category'], 'category'),
        (('credit_hours', 'credits'), row['credits'], 'credits'),
        (('canonical_plan', 'canonical_study_plan'), '2023/2024', 'plan'),
    ]
    for keys, expected, label in alias_groups:
        values = [str(meta[k]) for k in keys if meta.get(k) is not None]
        if not values or any(v != str(expected) for v in values):
            failures.append('identity_mismatch_' + label)
    adaptation = meta.get('project_adaptation') or {}
    legacy_active = meta.get('active_document') or {}
    recorded = {k: v for k, v in {
        'project_adaptation.active_pdf_sha256': adaptation.get('active_pdf_sha256'),
        'pdf_sha256': meta.get('pdf_sha256'),
        'active_document.sha256': legacy_active.get('sha256'),
    }.items() if v is not None}
    source = meta.get('source') or meta.get('original_source') or {}
    source_hash = source.get('sha256')
    source_id = source.get('original_course_id') or source.get('source_course_id')
    alignment = meta.get('source_alignment') or {}
    warnings = []
    if not recorded:
        warnings.append('legacy_active_hash_absent')
    if any(str(v).lower() != expected_sha for v in recorded.values()):
        warnings.append('historical_active_hash_differs_from_pinned_kb')
    if not source_hash:
        warnings.append('original_source_hash_unavailable_not_required')
    if not source_id or str(source_id) != cid:
        warnings.append('original_identity_not_confirmed')
    if alignment.get('source_to_catalog_equivalence_established') is not True:
        warnings.append('original_equivalence_not_independently_confirmed')
    # Always cite active project PDF, not original pages which were not rechecked.
    normalized = {
        'course_id': cid, 'course_name_ar': row['name_ar'],
        'course_name_en': meta.get('course_name_en') or meta.get('canonical_course_name_en'),
        'credit_hours': int(row['credits']), 'catalog_category': row['category'],
        'canonical_plan': '2023/2024', 'active_pdf': f'data/knowledge/raw/{cid}.pdf',
        'pinned_active_pdf_sha256': expected_sha, 'historical_active_hashes': recorded,
        'source_class': source_class(meta), 'recorded_original_source_type': source.get('source_type') or source.get('source_kind'),
        'recorded_original_filename': source.get('original_filename') or source.get('filename') or source.get('file_name') or source.get('source_filename'),
        'recorded_original_sha256': source_hash, 'recorded_original_course_id': source_id,
        'source_citation_kind': 'active_project_pdf_page', 'official_university_document': False,
        'original_source_independently_verified': False,
        'warnings': warnings,
    }
    return normalized, failures


def clean_heading(text: str) -> str:
    text = re.split(r'\s+[|·•—]\s+', text, maxsplit=1)[0]
    return ' '.join(re.sub(r'[^a-z0-9]+', ' ', text.casefold()).split())


def split_sections(pages: list[str]) -> dict[str, list[tuple[int, str]]]:
    """Recognize all eight boundaries, including protected sections.

    Unknown numbered headings are not guessed. Missing, out-of-order, or
    ambiguous heading sequences block the course instead of leaking policy.
    """
    sections: dict[str, list[tuple[int, str]]] = {}
    current = None
    for page, text in enumerate(pages, 1):
        for raw in text.splitlines():
            line = ' '.join(raw.split())
            if not line or _is_layout_artifact(line):
                continue
            m = NUMBERED.match(line)
            if m:
                sid, title = m.groups()
                title = clean_heading(title)
                matched = bool(re.search(HEADINGS[sid], title))
                if matched:
                    if sid == current:
                        continue  # repeated page heading
                    expected = f'{len(sections)+1:02d}'
                    if sid != expected:
                        raise ValueError(f'heading_order_or_gap:{sid}:page_{page}')
                    sections[sid] = []
                    current = sid
                    continue
                if re.search(HEADINGS['01'] + '|' + HEADINGS['05'] + '|' + HEADINGS['08'], title):
                    raise ValueError(f'ambiguous_protected_heading:{sid}:page_{page}')
            if current:
                sections[current].append((page, line))
    if set(sections) != set(HEADINGS):
        raise ValueError('missing_section_boundaries:' + ','.join(sorted(set(HEADINGS)-set(sections))))
    return sections


def text_quality(text: str) -> bool:
    # Detect visible encoding failures; semantic/RTL correctness needs review.
    return not (re.search(r'\?{4,}|\ufffd|[\ue000-\uf8ff]', text) or any(unicodedata.category(c) == 'Co' for c in text))


def educational_line(line: str) -> bool:
    return not (LABEL.search(line) or PLACEHOLDER.search(line) or POLICY.search(line))


def _mapped_content_block(text: str) -> bool:
    # Whole-block filtering avoids splicing the middle of a rejected sentence
    # into another one. Keep substantive paragraphs with historical caveats.
    if not text or layout_line(text) or _is_layout_artifact(text) or LABEL.search(text) or POLICY.search(text):
        return False
    if re.match(r'^(?:not provided|not available|not supplied|not stated|no (?:official|original|verified|university.issued)|unknown|to be (?:determined|confirmed)|instructor.defined|غير متوفر|غير متاح|غير محدد)', text, re.I):
        return False
    if re.search(r'\b(?:academic_rules\.json|prerequisites\.csv|ingestion_approved|retrieval_allowed|do not ingest|core only|core-owned)\b', text, re.I):
        return False
    return True


def _pack_blocks(blocks: list[str], max_words: int) -> list[str]:
    """Keep PDF blocks intact where possible; split oversized blocks only."""
    out, current = [], []
    size = 0
    for block in blocks:
        n = len(block.split())
        if current and size + n > max_words:
            out.append(' '.join(current)); current, size = [], 0
        if n > max_words:
            out.extend(_split_by_word_limit(block, max_words))
        else:
            current.append(block); size += n
    if current:
        out.append(' '.join(current))
    return out


def extract_candidates(record: dict, pages: list[str], max_words: int = 110, *, section_map: dict | None = None, page_blocks: list[list[str]] | None = None) -> tuple[list[dict], dict]:
    mapped = section_map is not None
    sections = (split_mapped_sections(pages, section_map, record['pinned_active_pdf_sha256'], page_blocks=page_blocks)
                if mapped else split_sections(pages))
    chunks, counts = [], {}
    removed, bad_quality = Counter(), Counter()
    cid = record['course_id']
    profile_only = mapped and (record['source_class'] == 'limited_catalog_profile' or cid in {'0142451','0142453'})
    profile_context = []
    if profile_only:
        # Keep the actual limitation/variable-content description as a separate
        # profile, not educational chunks or eligibility evidence.
        by_page = {}
        for page, block in sections['02']:
            if not layout_line(block) and not POLICY.search(block) and text_quality(block):
                by_page.setdefault(page, []).append(block)
        for page, blocks in by_page.items():
            profile_text = ' '.join(blocks)
            if profile_text not in ' '.join(pages[page-1].split()):
                raise ValueError('profile_context_not_contiguous_in_active_page')
            profile_context.append({'text': profile_text, 'source_file': record['active_pdf'],
                'active_pdf_page': page, 'active_pdf_sha256': record['pinned_active_pdf_sha256'],
                'citation_kind': 'active_project_pdf_page', 'official_university_document': False,
                'answer_scope': 'content_availability_only'})
    for sid in sorted(ALLOWED):
        if mapped and (profile_only or (cid == '0125220' and sid != '02') or (cid == '0420101' and sid not in {'02','07'})):
            counts[sid] = 0
            continue
        by_page = {}
        # None denotes a rejected block; never stitch across omitted text.
        for page, block in sections[sid]:
            good = _mapped_content_block(block) if mapped else educational_line(block)
            quality = text_quality(block)
            if not good or not quality:
                removed[sid] += 1
                if not quality: bad_quality[sid] += 1
                if mapped: by_page.setdefault(page, []).append(None)
                continue
            by_page.setdefault(page, []).append(block)
        before = len(chunks)
        for page, blocks in by_page.items():
            parts = []
            if mapped:
                run = []
                for block in blocks + [None]:
                    if block is None:
                        parts.extend(_pack_blocks(run, max_words)); run = []
                    else:
                        run.append(block)
            else:
                parts = _split_by_word_limit(' '.join(blocks), max_words)
            for part_no, part in enumerate(parts, 1):
                if len(part) < 25 or len(part.split()) < 4 or (not mapped and not educational_line(part)):
                    continue
                if mapped and not _mapped_content_block(part):
                    continue
                if mapped and part not in ' '.join(pages[page-1].split()):
                    raise ValueError('candidate_text_not_contiguous_in_active_page')
                key = digest(f'{cid}:{sid}:{page}:{part_no}:{record["pinned_active_pdf_sha256"]}:{part}'.encode())[:18]
                chunks.append({'chunk_id': f'{cid}-{sid}-{key}', 'course_id': cid, 'section_id': sid,
                    'text': part, 'source_file': record['active_pdf'], 'source_pages': [page], 'source_line_ranges': [],
                    'original_source_sha256': None, 'active_pdf_sha256': record['pinned_active_pdf_sha256'], 'active_pdf_page': page,
                    'source_class': record['source_class'], 'citation_kind': 'active_project_pdf_page',
                    'provenance_is_original_page_exact': False, 'content_scope': content_scope(record, sid),
                    'official_university_document': False, 'recorded_original_course_id': record.get('recorded_original_course_id'),
                    'schedule_scope': 'historical_or_illustrative_not_current'})
        counts[sid] = len(chunks)-before
    return chunks, {'chunks_by_section': counts, 'excluded_lines_by_section': dict(removed), 'encoding_issue_lines': dict(bad_quality),
        'profile_only': bool(profile_only), 'profile_context': profile_context,
        'normalized_sections': [{'section_id': sid, 'candidate_retrieval_allowed': sid in ALLOWED and bool(counts.get(sid)), 'active_pdf_pages': sorted({c['active_pdf_page'] for c in chunks if c['section_id']==sid}), 'citation_kind': 'active_project_pdf_page'} for sid in sorted(HEADINGS)]}


def scan(root: Path, baseline: dict) -> tuple[dict, list[dict]]:
    import pymupdf as fitz
    root = Path(root)
    with (root/'data/plan/courses.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    ids = [r['course_id'] for r in rows]
    pins = baseline['active_pdf_sha256']
    if len(set(ids)) != len(ids) or set(ids) != set(pins):
        raise ValueError('Pinned KB inventory and canonical catalog differ')
    if any(not re.fullmatch(r'[0-9a-f]{64}', v) for v in pins.values()):
        raise ValueError('Invalid inventory digest')
    map_path = root/MAP_PATH
    maps = None
    if map_path.is_file():
        manifest = read_json(map_path)
        if manifest.get("schema_version") != "rg08_project_kb_sections_v1":
            raise ValueError("Invalid project KB section manifest schema")
        maps = manifest["courses"]
        if set(maps) != set(pins):
            raise ValueError("Section manifest and pinned KB inventory differ")
    elif baseline.get("schema_version") == "rg08_project_kb_baseline_v1":
        raise ValueError("Pinned project KB requires section manifest")
    prereqs = {}
    with (root/'data/plan/prerequisites.csv').open(encoding='utf-8-sig', newline='') as f:
        for edge in csv.DictReader(f):
            prereqs.setdefault(edge['course_id'], []).append(edge['required_course_id'])
    records = []
    candidates = []
    for row in sorted(rows, key=lambda r:r['course_id']):
        cid = row['course_id']
        rec = {'course_id': cid, 'status': 'blocked', 'problems': []}
        try:
            meta_path = root/'data/knowledge/metadata'/f'{cid}.json'
            meta_bytes = meta_path.read_bytes()
            meta = json.loads(meta_bytes.decode('utf-8-sig'))
            projection, failures = normalize_metadata(meta, row, pins[cid])
            rec.update(projection)
            rec['metadata_sha256'] = digest(meta_bytes)
            rec['core_only_reference'] = {'direct_prerequisite_course_ids': sorted(prereqs.get(cid, [])), 'owner': 'Core', 'retrieval_allowed': False}
            old_core = (meta.get('core_rules_only') or {}).get('direct_prerequisite_course_ids')
            if old_core is None or sorted(old_core) != sorted(prereqs.get(cid, [])):
                rec['warnings'].append('legacy_core_metadata_normalized_from_plan_for_reference_only')
            rec['problems'].extend(failures)
            pdf_bytes = (root/rec['active_pdf']).read_bytes()
            rec['actual_active_pdf_sha256'] = digest(pdf_bytes)
            if rec['actual_active_pdf_sha256'] != pins[cid]:
                rec['problems'].append('active_pdf_changed_since_pinned_inventory')
            if rec['problems']:
                records.append(rec)
                continue
            with fitz.open(stream=pdf_bytes, filetype='pdf') as doc:
                if doc.needs_pass:
                    raise ValueError('encrypted_pdf')
                page_blocks = [[b[4] for b in p.get_text('blocks', sort=False) if b[6] == 0] for p in doc] if maps is not None else None
                pages = [''.join(blocks) for blocks in page_blocks] if page_blocks is not None else [p.get_text(sort=True) for p in doc]
            rec['active_pdf_page_count'] = len(pages)
            if not pages or not any(p.strip() for p in pages):
                raise ValueError('pdf_has_no_extractable_text')
            # A filename and metadata alone are insufficient to check PDF identity.
            if not re.search(rf'(?<!\d){cid}(?!\d)', pages[0]):
                raise ValueError('canonical_id_not_found_in_active_pdf')
            chunks, details = extract_candidates(rec, pages, section_map=maps[cid] if maps is not None else None, page_blocks=page_blocks)
            rec["section_boundaries_verified"] = True
            if maps is not None:
                rec["section_mapping_mode"] = "pinned_active_pdf_exact_anchors"
                if maps[cid].get("review_note"):
                    rec["warnings"].append(maps[cid]["review_note"])
            rec.update(details)
            rec['candidate_chunk_count'] = len(chunks)
            if details['encoding_issue_lines']:
                rec['warnings'].append('potential_text_encoding_loss_requires_review')
            if details['profile_only']:
                if not details['profile_context']:
                    raise ValueError('limited_profile_context_missing')
                rec['status'] = 'profile_only'
                rec['warnings'].append('no_fixed_educational_content_in_project_profile')
            elif not chunks:
                rec['status'] = 'limited_no_content'
                rec['problems'].append('no_substantive_educational_text')
            else:
                rec['status'] = 'candidate_content'
                if not any(c['section_id'] in {'02','03','04','06'} for c in chunks):
                    rec['status'] = 'limited_no_content'
                    rec['problems'].append('references_only_no_course_content')
                else:
                    candidates.extend(chunks)
            rec['review_excerpt'] = {sid: next((c['text'][:240] for c in chunks if c['section_id']==sid), '') for sid in sorted(ALLOWED)}
        except (OSError, ValueError, KeyError, TypeError, AttributeError, RuntimeError) as exc:
            rec['status'] = 'blocked'
            rec['problems'].append(str(exc))
        records.append(rec)
    validate_candidates(records, candidates)
    report = {
        'schema_version': 'rg08_project_kb_review_v2',
        'policy': 'project_kb_active_pdf', 'student_facing': False,
        'original_sources_independently_verified': False,
        'section_manifest_sha256': digest(map_path.read_bytes()) if maps is not None else None,
        'catalog_total': len(rows), 'status_counts': dict(Counter(r['status'] for r in records)),
        'source_classes': dict(Counter(r.get('source_class','unknown') for r in records)),
        'candidate_chunks': len(candidates),
        'section_boundaries_verified': sum(r.get('section_boundaries_verified', False) for r in records),
        'problem_counts': dict(Counter(p for r in records for p in r['problems'])),
        'courses': records,
    }
    return report, candidates


def validate_candidates(records: list[dict], chunks: list[dict]) -> None:
    """Structural checks only; these do not establish semantic correctness."""
    eligible = {r['course_id']: r for r in records if r['status'] == 'candidate_content'}
    if len({r['course_id'] for r in records}) != len(records):
        raise ValueError('duplicate_course_review_record')
    for r in records:
        if r['status'] != 'profile_only':
            continue
        if r.get('candidate_chunk_count') != 0 or not r.get('profile_context'):
            raise ValueError('profile_only_coverage_failure')
        for e in r['profile_context']:
            page = e.get('active_pdf_page')
            if (e.get('answer_scope') != 'content_availability_only' or not e.get('text') or POLICY.search(e['text'])
                    or e.get('source_file') != r['active_pdf'] or e.get('active_pdf_sha256') != r['actual_active_pdf_sha256']
                    or type(page) is not int or not 1 <= page <= r['active_pdf_page_count']
                    or e.get('citation_kind') != 'active_project_pdf_page' or e.get('official_university_document') is not False):
                raise ValueError('profile_only_provenance_failure')
    seen = set()
    counts = Counter()
    for c in chunks:
        r = eligible.get(c['course_id'])
        if r is None or c['chunk_id'] in seen or not c['chunk_id'].startswith(c['course_id']+'-'+c['section_id']+'-'):
            raise ValueError('candidate_identity_or_duplicate_failure')
        if c['section_id'] not in ALLOWED or c['source_file'] != r['active_pdf'] or c['active_pdf_sha256'] != r['actual_active_pdf_sha256']:
            raise ValueError('candidate_provenance_failure')
        page = c['active_pdf_page']
        if type(page) is not int or not 1 <= page <= r['active_pdf_page_count'] or c['source_pages'] != [page]:
            raise ValueError('candidate_page_failure')
        if (c.get('official_university_document') is not False or c.get('content_scope') != content_scope(r, c['section_id'])
                or c.get('source_class') != r['source_class'] or c.get('recorded_original_course_id') != r.get('recorded_original_course_id')
                or c.get('schedule_scope') != 'historical_or_illustrative_not_current'):
            raise ValueError('candidate_content_scope_failure')
        if c['citation_kind'] != 'active_project_pdf_page' or c['original_source_sha256'] is not None or c['provenance_is_original_page_exact'] is not False:
            raise ValueError('candidate_citation_kind_failure')
        seen.add(c['chunk_id'])
        counts[c['course_id']] += 1
    if set(counts) != set(eligible) or any(counts[cid] != row['candidate_chunk_count'] for cid,row in eligible.items()):
        raise ValueError('candidate_coverage_failure')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path.cwd())
    parser.add_argument('--out', type=Path, required=True, help='New directory outside repository')
    args = parser.parse_args()
    root = args.root.resolve()
    out = args.out.resolve()
    if out == root or root in out.parents:
        parser.error('--out must be outside repository')
    baseline = read_json(root/BASELINE)
    report, chunks = scan(root, baseline)
    out.mkdir(parents=True, exist_ok=False)
    dump(out/'review.json', report)
    dump(out/'candidate_chunks.json', {'schema_version': 'rg08_project_kb_candidate_v2', 'student_facing': False, 'chunks': chunks})
    dump(out/'course_profiles.json', {'schema_version': 'rg08_project_kb_profiles_v1', 'student_facing': False, 'courses': [{k:r.get(k) for k in ('course_id','course_name_ar','course_name_en','source_class','status','candidate_chunk_count','active_pdf','actual_active_pdf_sha256','active_pdf_page_count','profile_context','warnings','problems')} for r in report['courses']]})
    # The review file is the normalized overlay; the historical records remain intact.
    with (out/'course_status.csv').open('w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['course_id','source_class','status','candidate_chunk_count','problems','warnings'])
        w.writeheader()
        for r in report['courses']:
            w.writerow({k: '; '.join(r.get(k,[])) if k in {'problems','warnings'} else r.get(k) for k in w.fieldnames})
    print(json.dumps({k:v for k,v in report.items() if k!='courses'}, ensure_ascii=True, indent=2))
    print(f'ARTIFACTS: {out}')


if __name__ == '__main__':
    main()
