"""Reviewed, hash-bound section anchors for the selected project KB.

Read PDF content in its authored extraction order, not geometric sort order.
No fuzzy boundary guesses: a changed/ambiguous anchor requires a fresh review.
The manifest records actual headings, not original university source claims.
"""
from __future__ import annotations
import re

MAP_PATH = 'data/knowledge/metadata/rg08_project_kb_sections.json'
SEMANTIC_IDS = tuple(f'{i:02d}' for i in range(1, 9))


def normalized_line(line: str) -> str:
    return ' '.join(line.split())


def split_mapped_sections(pages: list[str], entry: dict, expected_sha: str, *, page_blocks: list[list[str]] | None = None) -> dict[str, list[tuple[int, str]]]:
    """Resolve reviewed exact page-local heading anchors and extract only spans between them."""
    if entry.get('active_pdf_sha256') != expected_sha:
        raise ValueError('section_map_pdf_digest_mismatch')
    lines = [[normalized_line(line) for line in page.splitlines()] for page in pages]
    flat = [(page, line) for page, group in enumerate(lines, 1) for line in group]
    block_ids = None
    if page_blocks is not None:
        if len(page_blocks) != len(pages):
            raise ValueError('page_block_count_mismatch')
        block_ids = []
        for page, blocks in enumerate(page_blocks, 1):
            rebuilt = []
            for block_no, block in enumerate(blocks):
                block_lines = block.splitlines()
                rebuilt.extend(normalized_line(line) for line in block_lines)
                block_ids.extend([(page, block_no)] * len(block_lines))
            if rebuilt != lines[page-1]:
                raise ValueError('page_block_text_mismatch')
    offsets = [0]
    for group in lines:
        offsets.append(offsets[-1] + len(group))
    found = []
    for boundary in entry['boundaries']:
        sid, page, markers = boundary['section_id'], boundary['page'], boundary['marker_lines']
        if sid not in SEMANTIC_IDS or type(page) is not int or not 1 <= page <= len(lines) or not markers or any(not isinstance(s, str) or not s.strip() for s in markers):
            raise ValueError('invalid_section_anchor')
        marker = [normalized_line(s) for s in markers]
        group = lines[page-1]
        hits = [i for i in range(len(group)-len(marker)+1) if group[i:i+len(marker)] == marker]
        if len(hits) != 1:
            raise ValueError(f'section_anchor_not_unique:{sid}:page_{page}:matches_{len(hits)}')
        start = offsets[page-1] + hits[0]
        end = start + len(marker)
        if found and start < found[-1][2]:
            raise ValueError('section_anchor_order_failure')
        found.append((sid, start, end))
    actual = tuple(dict.fromkeys(sid for sid, _, _ in found))
    # Only section 06 may be omitted: a reviewed mixed assessment/methods
    # section is deliberately assigned protected ID 05 instead.
    expected = tuple(s for s in SEMANTIC_IDS if s not in entry.get('omitted_semantic_sections', []))
    if set(entry.get('omitted_semantic_sections', [])) - {'06'} or actual != expected or any(a[0] > b[0] for a,b in zip(found, found[1:])):
        raise ValueError('section_anchor_sequence_failure')
    sections = {sid: [] for sid in SEMANTIC_IDS}
    for i, (sid, start, end) in enumerate(found):
        # An omitted continuation heading is a real gap in the source text.
        # Retain a break so chunking never joins across it on the same page.
        if sections[sid] and start < len(flat):
            sections[sid].append((flat[start][0], ''))
        stop = found[i+1][1] if i+1 < len(found) else len(flat)
        if block_ids is None:
            sections[sid].extend((p, line) for p, line in flat[end:stop] if line)
        else:
            from itertools import groupby
            for (page, _), indexes in groupby(range(end, stop), key=block_ids.__getitem__):
                text = ' '.join(flat[j][1] for j in indexes if flat[j][1])
                if text:
                    sections[sid].append((page, text))
    return sections


_LAYOUT = re.compile(r'^(?:REGISTERGUARD\s*(?:[/·•|]|$)|RG\s*-?\s*0?8\s*(?:[/·•|]|$)|GROUP\s+\d+\s*(?:[/·|]|$)|PAGE\s+\d+(?:\s*(?:/|OF)\s*\d+)?\s*$|\d{7}\s*[|·]\s*\d+\s*/\s*\d+\s*$|SOURCE COURSE-ID MISMATCH\s*\||(?:COURSE CONTENT|SOURCE-QUALIFIED COURSE CONTENT|SOURCE-TRACED TEACHING PLAN|HISTORICAL ASSESSMENT AND PRACTICAL PROJECT|ACTIVITIES, REFERENCES AND CORE ALIGNMENT)\s*(?:[·/|]|$)|PROJECT ADAPTATION\s*[—-]\s*NOT UNIVERSITY ISSUED)', re.I)
_SOURCE_LABEL = re.compile(r'^(?:original (?:physical )?(?:source(?: physical)?(?: PDF)?|PDF|DOCX?|document)\s*(?:page\(s\)|pages?|p\.|pp\.|:)|source (?:DOCX?|PDF|TXT)\s*(?:p\.|pp\.|lines?)|original uploaded (?:PDF|JPEG)|original source TXT lines|original source physical PDF page|\d{7}\s*$)', re.I)


def layout_line(line: str) -> bool:
    line = normalized_line(line)
    if _LAYOUT.search(line) or _SOURCE_LABEL.search(line):
        return True
    compact = re.sub(r'\s+', '', line).upper()
    # Letter-spaced decorative headers; require strong layout-specific tokens.
    if compact.startswith(('REGISTERGUARD','COURSECONTENT·','SOURCESNAPSHOT·','SOURCEASSESSMENT·','HISTORICALASSESSMENT·','SOURCE-QUALIFIEDCOURSECONTENT')):
        if '·' in line or '•' in line or '/' in line or 'RG-08' in compact:
            return True
    return bool(re.fullmatch(r'0[1-8]', line) or re.fullmatch(r'\d{7}\s*[|·]\s*(?:page\s*)?\d+\s*/\s*\d+', line, re.I))


def content_scope(record: dict, sid: str) -> str:
    cid = record['course_id']
    if cid in {'0142451','0142453'}:
        return 'variable_content_profile_only'
    if cid == '0125220':
        return 'shared_overview_related_source_only'
    original = record.get('recorded_original_course_id')
    if original and str(original).zfill(7) != cid:
        return 'related_source_adaptation_unverified'
    if record['source_class'] == 'project_authored_supplementary' or (cid == '0142351' and sid != '02'):
        return 'project_authored_supplementary'
    if record['source_class'] == 'supplied_course_information':
        return 'supplied_course_information_unverified'
    return 'project_adapted_content'
