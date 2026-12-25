import type { BrowserAuditResult, CatalogResponse, EligibilityRequest } from './contracts';

type DemoSnapshot = {
  schema: 'registerguard_pages_demo_v1';
  results: Record<string, BrowserAuditResult>;
};

const demoRoot = `${import.meta.env.BASE_URL}demo/`;
let snapshotPromise: Promise<DemoSnapshot> | undefined;

async function loadJson<T>(name: string): Promise<T> {
  const response = await fetch(`${demoRoot}${name}`, { headers: { Accept: 'application/json' } });
  if (!response.ok) throw new Error('The static demo data is unavailable. / بيانات العرض التجريبي غير متاحة.');
  return response.json() as Promise<T>;
}

export const pagesDemoApi = {
  getCatalog: () => loadJson<CatalogResponse>('catalog.json'),
  getAdvisorReadiness: async () => ({
    status: 'unavailable', catalog: 'available',
    llm_provider: 'openai', llm_model: 'gpt-6-luna', llm_status: 'missing',
    knowledge: 'unavailable', content_release: 'review_pending', messaging: 'disabled',
  }),
  async checkEligibility(payload: EligibilityRequest): Promise<BrowserAuditResult> {
    if (
      payload.completed_course_ids.length !== 0 ||
      payload.desired_course_ids.length !== 1 ||
      payload.academic_context !== undefined ||
      payload.message.trim() !== ''
    ) {
      throw new Error('Pages demo: check one desired course with no completed courses or extra facts. / نسخة العرض: افحص مقررًا واحدًا دون مقررات مكتملة أو معلومات إضافية.');
    }
    snapshotPromise ??= loadJson<DemoSnapshot>('eligibility.json');
    const snapshot = await snapshotPromise;
    if (snapshot.schema !== 'registerguard_pages_demo_v1') {
      throw new Error('The static demo data is invalid. / بيانات العرض التجريبي غير صالحة.');
    }
    const result = snapshot.results[payload.desired_course_ids[0]];
    if (!result) throw new Error('This course is not in the static demo. / هذا المقرر غير موجود في نسخة العرض.');
    return result;
  },
};
