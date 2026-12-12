import { afterEach, expect, it, vi } from 'vitest';
import { createAdvisorGateway } from './advisorGateway';

afterEach(() => vi.unstubAllGlobals());

it('keeps the conversation id in the gateway and sends only safe reply fields to the UI', async () => {
  const identifier = 'a'.repeat(32);
  const fetchMock = vi.fn()
    .mockResolvedValueOnce({ ok: true, json: async () => ({ conversation_id: identifier, kind: 'review', text: 'Needs review', retrieved_evidence: 'PRIVATE' }) })
    .mockResolvedValueOnce({ ok: true, json: async () => ({ conversation_id: identifier, kind: 'clarification', text: 'Which course?' }) })
    .mockResolvedValueOnce({ ok: true });
  vi.stubGlobal('fetch', fetchMock);
  const gateway = createAdvisorGateway();

  expect(await gateway.send('First', new AbortController().signal)).toEqual({ kind: 'review', text: 'Needs review' });
  await gateway.send('Second', new AbortController().signal);
  expect(JSON.parse(fetchMock.mock.calls[1][1].body).conversation_id).toBe(identifier);
  await gateway.reset();
  expect(fetchMock.mock.calls[2][0]).toBe('/api/v1/advisor/reset');
  expect(JSON.parse(fetchMock.mock.calls[2][1].body).conversation_id).toBe(identifier);
});
