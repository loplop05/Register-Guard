type Language = 'ar' | 'en';
type PilotReference = { section: string; active_page: number } & (
  { recorded_original_page: number; recorded_original_pages?: never }
  | { recorded_original_pages: number[]; recorded_original_page?: never }
);
export type AcademicPresentation = {
  scope: 'local_pilot' | 'released';
  course_id: string;
  course_title: string;
  operation: 'overview' | 'topics' | 'outcomes' | 'focused';
  language: Language;
  coverage: 'full' | 'partial';
  sections: { text: string; language: Language; references: number[] }[];
  pilot_references: PilotReference[];
};

const privateText = /[a-f0-9]{64}|file:\/\/|(?:^|\s)(?:[a-z]:[\\/]|\/[^\s/]+\/|\\\\)/i;
const pilotSections = ['Course description', 'Learning outcomes', 'وصف المقرر', 'مخرجات التعلم'];
const operations = ['overview', 'topics', 'outcomes', 'focused'];

function exact(value: unknown, keys: string[]): value is Record<string, unknown> {
  return !!value && typeof value === 'object' && !Array.isArray(value)
    && Object.keys(value).length === keys.length && keys.every(key => Object.hasOwn(value, key));
}
function safeText(value: unknown, max: number): value is string {
  return typeof value === 'string' && value.trim().length > 0 && value.length <= max && !privateText.test(value);
}
function integer(value: unknown, max: number): value is number {
  return typeof value === 'number' && Number.isSafeInteger(value) && value >= 1 && value <= max;
}
function language(value: unknown): value is Language {
  return value === 'ar' || value === 'en';
}

function safeReference(value: unknown): boolean {
  const baseKeys = ['section', 'active_page'];
  if (!exact(value, [...baseKeys, 'recorded_original_page'])
    && !exact(value, [...baseKeys, 'recorded_original_pages'])) return false;
  if (typeof value.section !== 'string' || !pilotSections.includes(value.section) || !integer(value.active_page, 999)) return false;
  if ('recorded_original_page' in value) return integer(value.recorded_original_page, 999);
  const pages = value.recorded_original_pages;
  return Array.isArray(pages) && pages.length >= 2 && pages.length <= 10
    && pages.every((page, index) => integer(page, 999) && (index === 0 || page > pages[index - 1]));
}

export function parseAcademicPresentation(value: unknown, approvedCount: number): AcademicPresentation | null {
  if (!exact(value, ['scope', 'course_id', 'course_title', 'operation', 'language', 'coverage', 'sections', 'pilot_references'])
    || typeof value.course_id !== 'string' || !/^\d{7}$/.test(value.course_id)
    || !safeText(value.course_title, 192) || typeof value.operation !== 'string' || !operations.includes(value.operation)
    || !language(value.language) || (value.coverage !== 'full' && value.coverage !== 'partial')
    || !Array.isArray(value.pilot_references) || value.pilot_references.length > 16
    || !Array.isArray(value.sections) || value.sections.length < 1 || value.sections.length > 16) return null;
  const pilot = value.scope === 'local_pilot';
  if (pilot ? approvedCount !== 0 || value.pilot_references.length === 0
    : value.scope !== 'released' || approvedCount === 0 || value.pilot_references.length !== 0) return null;
  const count = pilot ? value.pilot_references.length : approvedCount;
  if (!value.pilot_references.every(safeReference)) return null;
  const replyLanguage = value.language;
  const partial = value.coverage === 'partial';
  if (!value.sections.every(section => exact(section, ['text', 'language', 'references'])
    && safeText(section.text, 1600) && language(section.language) && (partial || section.language === replyLanguage)
    && Array.isArray(section.references) && section.references.length >= 1 && section.references.length <= 10
    && new Set(section.references).size === section.references.length
    && section.references.every(reference => integer(reference, count)))) return null;
  return value as AcademicPresentation;
}
