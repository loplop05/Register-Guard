import type { BrowserAuditResult, CatalogResponse, EligibilityRequest } from './contracts';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    ...init,
    headers: { Accept: 'application/json', ...(init?.body ? { 'Content-Type': 'application/json' } : {}), ...init?.headers },
  });
  if (!response.ok) {
    const body = await response.json().catch(() => null) as { detail?: string } | null;
    throw new Error(body?.detail ?? `RegisterGuard service returned ${response.status}.`);
  }
  return response.json() as Promise<T>;
}

export const apiClient = {
  getCatalog: () => request<CatalogResponse>('/api/v1/catalog'),
  getAdvisorReadiness: (signal?: AbortSignal) => request<unknown>(
    '/api/v1/advisor/readiness', signal ? { signal } : undefined,
  ),
  checkEligibility: (payload: EligibilityRequest) => request<BrowserAuditResult>(
    '/api/v1/eligibility/check', { method: 'POST', body: JSON.stringify(payload) },
  ),
};
