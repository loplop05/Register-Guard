type ApprovedCitation = {
  course_id: string;
  source_id: string;
  source_title: string;
  source_classification: string;
  document_version: string;
  section: string;
  page: number;
  excerpt: string;
  url?: string;
};

export type ApprovedSourceBundle = {
  status: 'approved';
  course_id: string;
  release_approved: true;
  source_use_authorized: true;
  independent_academic_review_approved: true;
  citations: ApprovedCitation[];
};

function record(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function exactKeys(value: Record<string, unknown>, required: string[], optional: string[] = []): boolean {
  const keys = Object.keys(value);
  return required.every(key => keys.includes(key)) && keys.every(key => required.includes(key) || optional.includes(key));
}

function nonEmptyText(value: unknown, max: number): value is string {
  if (typeof value !== 'string' || value.trim().length === 0 || value.length > max) return false;
  return !Array.from(value).some(character => {
    const code = character.charCodeAt(0);
    return code < 32 && code !== 9 && code !== 10 && code !== 13;
  });
}

function safeUrl(value: unknown): value is string {
  if (!nonEmptyText(value, 2048) || /[\s\\]/.test(value)) return false;
  const authority = /^https:\/\/([^/?#]+)/i.exec(value)?.[1];
  if (!authority || authority.includes('@')) return false;
  try {
    const url = new URL(value);
    return url.protocol === 'https:' && !url.username && !url.password
      && !privateText.test(decodeURIComponent(value));
  } catch {
    return false;
  }
}

const privateText = /[a-f0-9]{64}|file:\/\/|(?:^|\s)(?:[a-z]:[\\/]|\/[^\s/]+\/|\\\\)/i;

function parseCitation(value: unknown, courseId: string): ApprovedCitation | null {
  if (!record(value) || !exactKeys(value,
    ['course_id', 'source_id', 'source_title', 'source_classification', 'document_version', 'section', 'page', 'excerpt'], ['url'])) return null;
  const sourceId = value.source_id;
  if (!nonEmptyText(value.course_id, 7) || !/^\d{7}$/.test(value.course_id) || value.course_id !== courseId) return null;
  if (!nonEmptyText(sourceId, 80) || !/^[a-z0-9][a-z0-9._-]*$/i.test(sourceId) || privateText.test(sourceId)) return null;
  if (!nonEmptyText(value.source_title, 200) || !nonEmptyText(value.source_classification, 100)
    || !nonEmptyText(value.document_version, 120) || !nonEmptyText(value.section, 120)
    || !nonEmptyText(value.excerpt, 1600)) return null;
  if ([value.source_title, value.source_classification, value.document_version, value.section, value.excerpt]
    .some(text => privateText.test(text))) return null;
  if (!Number.isSafeInteger(value.page) || Number(value.page) < 1) return null;
  if (value.url !== undefined && !safeUrl(value.url)) return null;
  return {
    course_id: value.course_id,
    source_id: sourceId,
    source_title: value.source_title,
    source_classification: value.source_classification,
    document_version: value.document_version,
    section: value.section,
    page: Number(value.page),
    excerpt: value.excerpt,
    ...(typeof value.url === 'string' ? { url: value.url } : {}),
  };
}

export function parseApprovedSourceBundle(value: unknown): ApprovedSourceBundle | null {
  if (!record(value) || !exactKeys(value, [
    'status', 'course_id', 'release_approved', 'source_use_authorized',
    'independent_academic_review_approved', 'citations',
  ])) return null;
  if (value.status !== 'approved' || value.release_approved !== true
    || value.source_use_authorized !== true || value.independent_academic_review_approved !== true
    || !nonEmptyText(value.course_id, 7) || !/^\d{7}$/.test(value.course_id)
    || !Array.isArray(value.citations) || value.citations.length < 1 || value.citations.length > 10) return null;
  const citations = value.citations.map(item => parseCitation(item, value.course_id as string));
  if (citations.some(item => item === null)) return null;
  return {
    status: 'approved',
    course_id: value.course_id,
    release_approved: true,
    source_use_authorized: true,
    independent_academic_review_approved: true,
    citations: citations as ApprovedCitation[],
  };
}
