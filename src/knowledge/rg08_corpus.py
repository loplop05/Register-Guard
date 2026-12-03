"""Section-aware PDF extraction and provenance-preserving chunk creation."""
from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path
from .rg08_audit import audit_corpus, ALLOWED_SECTIONS

# Strictly recognize the numbered headers of the *adapted* RG-08 PDF.
# Earlier regexes missed real headers containing "&" or "/", and then
# accidentally appended protected section 08 to content section 06.  This
# implementation fails closed if an unrecognized numbered section begins.
_NUMBERED_HEADING = re.compile(r"^(0[1-8])\s+(.+)$", re.IGNORECASE)


def _heading_title(text: str) -> str:
    # Separate a heading from a provenance/footer label, e.g. "| source p.1".
    main = re.split(r"\s+[|·•—]\s+", text, maxsplit=1)[0]
    main = main.replace("&", " and ").replace("/", " and ")
    main = re.sub(r"[^a-z0-9]+", " ", main.casefold())
    return " ".join(main.split())


def _matches_section(section_id: str, header: str) -> bool:
    h = _heading_title(header)
    checks = {
        "01": lambda: "identity" in h and ("source" in h or "provenance" in h),
        "02": lambda: "course description" in h or "course overview" in h,
        "03": lambda: "learning outcome" in h or "learning objective" in h,
        "04": lambda: "weekly topic" in h or "topic progression" in h or "training schedule" in h,
        "05": lambda: "assessment" in h or "grading snapshot" in h,
        "06": lambda: ("practical" in h and ("task" in h or "activit" in h or "training" in h))
                     or ("asynchronous activit" in h)
                     or ("lab" in h and "activit" in h),
        "07": lambda: "reference" in h or "learning resource" in h,
        "08": lambda: "alignment" in h and ("usage" in h or "rule" in h or "core" in h),
    }
    return bool(checks[section_id]())


def _sections_per_page(doc) -> dict[str, list[tuple[int, str]]]:
    """Split adapted-PDF content by numbered RG-08 section; fail closed.

    Source pages are NOT inferred from the adapted PDF. Citation metadata
    must still provide original source pages from a human-reviewed manifest.
    A section's heading line is never returned as content for another section.
    """
    found: dict[str, list[tuple[int, str]]] = {}
    current: str | None = None
    for page_no, page in enumerate(doc, 1):
        for raw_line in page.get_text(sort=True).splitlines():
            line = " ".join(raw_line.split())
            if not line:
                continue
            # Printed project page headers appear before the next numbered section.
            # If retained, the preceding section can silently inherit policy/header
            # text from the following physical PDF page. These exact headers are
            # document layout, NOT educational evidence.
            if _is_layout_artifact(line):
                continue
            match = _NUMBERED_HEADING.match(line)
            if match:
                sid, header = match.groups()
                if not _matches_section(sid, header):
                    # A weekly table can contain rows such as "01 Review Java".
                    # These are NOT section headings; retain them as content.
                    # However, heading-like policy/identity lines are never
                    # appended into a preceding retrieval section.
                    h = _heading_title(header)
                    protected_words = (
                        "registration", "eligibility", "prerequisite",
                        "alignment", "usage", "policy", "source provenance",
                        "assessment snapshot", "learning resources",
                    )
                    if sid in ("07", "08") and any(word in h for word in protected_words):
                        raise ValueError(
                            f"Unrecognized RG-08 section heading on active PDF p.{page_no}: {line[:120]}"
                        )
                    if current:
                        found[current].append((page_no, line))
                    continue
                if current is not None and int(sid) < int(current):
                    raise ValueError(
                        f"Out-of-order RG-08 section {sid} on active PDF p.{page_no}"
                    )
                current = sid
                found.setdefault(sid, [])
                continue
            if current:
                found[current].append((page_no, line))
    return found


def _split_by_word_limit(text: str,max_words:int=110,overlap:int=18)->list[str]:
    words=text.split()
    if not words:return []
    if max_words < 5 or overlap>=max_words:raise ValueError('invalid chunk size')
    out=[]
    for i in range(0,len(words),max_words-overlap):
        chunk=words[i:i+max_words]
        if not chunk:break
        out.append(" ".join(chunk))
        if i+max_words>=len(words):break
    return out


# RG08-04 hygiene: project-generated repeating PDF headers/footers are layout,
# never original source evidence. Removing them must not change source page maps.
_REGISTERGUARD_FOOTER = re.compile(
    r"^REGISTERGUARD\s*/\s*RG-08\s*/", re.IGNORECASE
)
_UNOFFICIAL_FOOTER = re.compile(
    r"^Unofficial\s+project\s+adaptation(?:\s*[|]\s*\d+\s*/\s*\d+)?\s*$",
    re.IGNORECASE,
)
# Exact, known RegisterGuard page subheaders. Deliberately narrow: never strip
# arbitrary lines containing 'SOURCE-TRACED' from an educational paragraph.
_RG08_PAGE_SUBHEADER = re.compile(
    r"^SOURCE-TRACED\s+(?:COURSE\s+CONTENT|POLICIES,\s*ACTIVITIES\s+AND\s+ALIGNMENT)\s*/\s*\d{7}$",
    re.IGNORECASE,
)


def _is_layout_artifact(line: str) -> bool:
    """Drop exact repeating RegisterGuard footer lines, not course content."""
    norm = " ".join(line.split())
    return bool(
        _REGISTERGUARD_FOOTER.match(norm)
        or _UNOFFICIAL_FOOTER.fullmatch(norm)
        or _RG08_PAGE_SUBHEADER.fullmatch(norm)
    )


def _chunks_from_section(meta:dict,section:dict,lines:list[tuple[int,str]],max_words:int=110)->list[dict]:
    # Exclude the section's header and source-label, and skip trivial empty sections.
    # All source evidence is inferred from the REVIEWED section manifest, not PDF pagination.
    blocks=[]
    for pg,ln in lines:
        if _is_layout_artifact(ln):
            continue
        if re.search(r"^(Original\s+source|Source:\s*|Generated\s+draft)",ln,re.I):
            continue
        if re.search(r"(?:not provided in source|no original weekly teaching plan exists)",ln,re.I):
            continue
        blocks.append((pg,ln))
    if not blocks:return []
    collected=[]
    # Separate by active PDF page, retaining exact active page in each evidence record.
    pg_groups: dict[int,list[str]]={}
    for pg,line in blocks:pg_groups.setdefault(pg,[]).append(line)
    for page, pg_lines in pg_groups.items():
        for n,chunk in enumerate(_split_by_word_limit(" ".join(pg_lines),max_words),1):
            if len(chunk)<55:continue
            cid=meta['canonical_course_id'];sec=section['section_id'];file_sha=meta['project_adaptation']['active_pdf_sha256']
            chunk_hash=hashlib.sha256(f"{cid}:{sec}:{page}:{n}:{file_sha}:{chunk}".encode()).hexdigest()[:18]
            collected.append({
                "chunk_id":f"{cid}-{sec}-{chunk_hash}","course_id":cid,
                "section_id":sec,"text":chunk,
                "source_file":section.get("source_file") or meta.get("source",{}).get("original_filename"),
                "source_pages":section.get("source_pages") or [],
                "source_line_ranges":section.get("source_line_ranges") or [],
                "original_source_sha256":section.get("original_source_sha256") or meta['source']['sha256'],
                "active_pdf_sha256":file_sha,"active_pdf_page":page,
                "source_year":(meta.get('source') or {}).get('source_study_plan_as_printed'),
                "provenance_is_original_page_exact":len(section.get("source_pages") or [])==1,
            })
    return collected



_STRUCTURED_KEYS = {
    '03': ('text', 'description', 'learning_outcome', 'objective'),
    '04': ('topic', 'title', 'lecture', 'weekly_focus', 'unit'),
    '06': ('activity', 'task', 'lab', 'practice'),
    '07': ('citation', 'reference', 'publication', 'description', 'items'),
}


def _item_text(obj,section_id):
    """Extract curator-authored source text, rather than PDF-rendered RTL fragments."""
    if isinstance(obj,str):return obj.strip()
    if isinstance(obj,list):return ' '.join(filter(None,(_item_text(x,section_id) for x in obj)))
    if not isinstance(obj,dict):return ''
    data=[]
    for key,value in obj.items():
        if key in ('provenance','source_pages','source_lines','source_line_ranges','source_file','source_sha256','source_ref','week','code','assessment_only','review_status'):
            continue
        if any(x in key.lower() for x in _STRUCTURED_KEYS[section_id]):
            phrase=_item_text(value,section_id)
            if phrase:data.append(phrase)
    return ' '.join(data)


def _iter_source_items(meta,section_id):
    key={'03':'learning_outcomes','04':'weekly_topics','06':'asynchronous_activities','07':'references_and_resources'}.get(section_id)
    if key is None:return []
    data=meta.get(key)
    if data is None:return []
    if isinstance(data,list):return data
    if isinstance(data,dict):
        # Outcome category arrays and references can be grouped dictionaries.
        items=[]
        for k,v in data.items():
            if isinstance(v,list):items.extend(v)
            elif isinstance(v,dict):items.append(v)
        # A bare dictionary of text (e.g. references) without nested lists.
        return items or [data]
    return []


def _structured_chunks(meta,section,max_words=110):
    sid=section['section_id']
    if sid not in _STRUCTURED_KEYS:return []
    rows=[]
    for item_no,item in enumerate(_iter_source_items(meta,sid),1):
        if not isinstance(item,dict):
            # Refuse unverified free-standing strings with no item page lineage.
            continue
        if 'generated' in str(item.get('provenance','')).lower():continue
        source_pages=item.get('source_pages') or []
        source_lines=item.get('source_lines') or []
        if not source_pages and not source_lines:continue
        text=_item_text(item,sid)
        if not text or len(text)<24:continue
        if 'week' in item:text=f"Week {item['week']}: "+text
        if 'code' in item:text=str(item['code'])+': '+text
        for split_no,chunk in enumerate(_split_by_word_limit(text,max_words),1):
            cid=meta['canonical_course_id']; sha=meta['project_adaptation']['active_pdf_sha256']
            part_hash=hashlib.sha256(f'{cid}:{sid}:{item_no}:{split_no}:{sha}:{chunk}'.encode()).hexdigest()[:18]
            rows.append({
                'chunk_id':f'{cid}-{sid}-{part_hash}',
                'course_id':cid,'section_id':sid,'text':chunk,
                'source_file':section.get('source_file') or meta['source']['original_filename'],
                'source_pages':source_pages,
                'source_line_ranges':[[int(x),int(x)] for x in source_lines if isinstance(x,int)],
                'original_source_sha256':section.get('original_source_sha256') or meta['source']['sha256'],
                'active_pdf_sha256':sha,'active_pdf_page':None,
                'source_year':meta['source'].get('source_study_plan_as_printed'),
                'provenance_is_original_page_exact':len(source_pages)==1,
                'extraction_method':'structured_source_review_metadata',
            })
    return rows

def build_corpus(root:Path, *, limit_ids:list[str]|None=None, max_words:int=110)->dict:
    """Construct memory-persistable index of ONLY human-approved materials.

    Never auto-approves, and never indexes section 01/05/08. Raises on parsing
    failures of an approved document rather than silently exposing mixed content.
    """
    try:
        import fitz  # PyMuPDF; intentionally optional until build time
    except ImportError as exc:
        raise RuntimeError("Install pymupdf to build the RG-08 corpus") from exc
    root=Path(root)
    audit=audit_corpus(root)
    allowed_ids={r["course_id"] for r in audit["courses"] if r["approved_for_index"]}
    if limit_ids is not None:allowed_ids.intersection_update(limit_ids)
    all_chunks=[];versions={};errors=[]
    for cid in sorted(allowed_ids):
        meta=json.loads((root/'data/knowledge/metadata'/f'{cid}.json').read_text(encoding='utf-8-sig'))
        pdf=root/'data/knowledge/raw'/f'{cid}.pdf'
        with fitz.open(str(pdf)) as doc:
            extracted=_sections_per_page(doc)
        # A missing section boundary can leak section 05/08 policy into allowed 02/03/04; fail closed.
        missing_headers=[f"{i:02d}" for i in range(1,9) if f"{i:02d}" not in extracted]
        if missing_headers:
            errors.append(f"{cid}: cannot safely split PDF; missing headings {missing_headers}")
            continue
        retrieval_sections=[s for s in meta['rag_sections'] if s.get('retrieval_allowed') is True and s['section_id'] in ALLOWED_SECTIONS]
        for s in retrieval_sections:
            sid=s['section_id']
            if sid not in extracted:
                errors.append(f'{cid}: approved section {sid} missing numbered heading in PDF')
                continue
            # Structured source data preserves original Arabic Unicode/RTL and often
            # supplies more precise item-level page/line citations.
            chunks=_structured_chunks(meta,s,max_words)
            if not chunks:chunks=_chunks_from_section(meta,s,extracted[sid],max_words)
            if not chunks:
                errors.append(f'{cid}: approved section {sid} contains no substantive content')
            all_chunks.extend(chunks)
        versions[cid]={
            'original_filename':meta['source']['original_filename'],
            'original_source_sha256':meta['source']['sha256'],
            'source_year':meta['source'].get('source_study_plan_as_printed'),
            'active_pdf_sha256':meta['project_adaptation']['active_pdf_sha256'],
        }
    if errors:
        raise ValueError('Approved-source parsing failed (index not saved): '+'; '.join(errors))
    return {
        'schema_version':'rg08_index_v1',
        'producer':'RG08 source-only approved corpus builder',
        'eligibility_owner':'Deterministic Core, never RAG',
        'catalog_total':audit['catalog_total'],
        'approved_courses':sorted(allowed_ids),
        'chunks':all_chunks,
        'source_versions':versions,
        'audit_counts':{k:audit[k] for k in ['catalog_total','metadata_records','active_pdf_hashes_match','approved_for_index','blocked']},
    }
