import type { BrowserAuditResult } from './contracts';

const COURSE_ID = /^[0-9]{7}$/;
const STATUSES = new Set(['eligible', 'ineligible', 'already_completed', 'needs_review']);

export function validateAuditResult(value: unknown, desiredIds: string[]): value is BrowserAuditResult {
  if (!value || typeof value !== 'object') return false;
  const result = value as Record<string, unknown>;
  if (result.data_source !== 'project_reviewed_pilot' ||
      typeof result.advisory_notice !== 'string' ||
      !Array.isArray(result.checks) || !Array.isArray(result.alternatives)) return false;

  const ids = new Set(desiredIds);
  if (result.checks.length !== ids.size) return false;
  const seen = new Set<string>();
  for (const item of result.checks) {
    if (!item || typeof item !== 'object') return false;
    const check = item as Record<string, unknown>;
    if (typeof check.course_id !== 'string' || !COURSE_ID.test(check.course_id) ||
        !ids.has(check.course_id) || seen.has(check.course_id) ||
        typeof check.status !== 'string' || !STATUSES.has(check.status) ||
        typeof check.reason !== 'string' || !Array.isArray(check.missing_prerequisites) ||
        !check.missing_prerequisites.every((id) => typeof id === 'string' && COURSE_ID.test(id)) ||
        !Array.isArray(check.unmet_conditions) ||
        (check.status === 'eligible' && (check.missing_prerequisites.length > 0 || check.unmet_conditions.length > 0)) ||
        !check.unmet_conditions.every((issue) => issue && typeof issue === 'object' &&
          typeof issue.code === 'string' &&
          (issue.status === 'failed' || issue.status === 'unknown') &&
          typeof issue.reason === 'string')) return false;
    seen.add(check.course_id);
  }
  return result.alternatives.every((item) => item && typeof item === 'object' &&
    typeof item.course_id === 'string' && COURSE_ID.test(item.course_id) &&
    typeof item.reason === 'string');
}
