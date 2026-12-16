import { afterEach, expect, it, vi } from 'vitest';
import { pagesDemoApi } from './pagesDemo';

afterEach(() => vi.unstubAllGlobals());

it('serves one saved Core result without calling the API', async () => {
  const result = {
    checks: [{ course_id: '0101101', status: 'eligible', reason: 'Fixture', missing_prerequisites: [] }],
    alternatives: [], data_source: 'project_reviewed_pilot', advisory_notice: 'Demo',
  };
  const fetchMock = vi.fn().mockResolvedValue({
    ok: true, json: async () => ({ schema: 'registerguard_pages_demo_v1', results: { '0101101': result } }),
  });
  vi.stubGlobal('fetch', fetchMock);

  const actual = await pagesDemoApi.checkEligibility({
    completed_course_ids: [], desired_course_ids: ['0101101'], message: '',
  });

  expect(actual).toEqual(result);
  expect(fetchMock).toHaveBeenCalledOnce();
  expect(fetchMock.mock.calls[0][0]).toBe('/demo/eligibility.json');
  expect((await pagesDemoApi.getAdvisorReadiness()).content_release).toBe('review_pending');
});

it('rejects a request outside the saved synthetic profile', async () => {
  const fetchMock = vi.fn();
  vi.stubGlobal('fetch', fetchMock);

  await expect(pagesDemoApi.checkEligibility({
    completed_course_ids: ['0101140'], desired_course_ids: ['0101101'], message: '',
  })).rejects.toThrow('Pages demo');
  await expect(pagesDemoApi.checkEligibility({
    completed_course_ids: [], desired_course_ids: ['0101101', '0101140'], message: '',
  })).rejects.toThrow('Pages demo');
  expect(fetchMock).not.toHaveBeenCalled();
});
