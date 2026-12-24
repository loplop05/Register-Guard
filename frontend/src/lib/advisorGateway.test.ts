import { afterEach, expect, it, vi } from 'vitest';
import {
  advisorLocalCourses,
  createAdvisorGateway,
  advisorMessaging,
  readAdvisorCourseContext,
} from './advisorGateway';

afterEach(() => vi.unstubAllGlobals());

it('decodes fragmented UTF-8 stream frames and requires a single terminal reply', async () => {
  const bytes = new TextEncoder().encode([
    { event: 'progress', value: 'checking' },
    { event: 'content', value: 'تراكيب البيانات' },
    { event: 'done', value: { conversation_id: 'a'.repeat(32), kind: 'answer', text: 'تراكيب البيانات' } },
  ].map(frame => JSON.stringify(frame) + '\n').join(''));
  const response = new Response(new ReadableStream({
    start(controller) {
      for (const byte of bytes) controller.enqueue(Uint8Array.of(byte));
      controller.close();
    },
  }), { headers: { 'Content-Type': 'application/x-ndjson' } });
  const fetchMock = vi.fn().mockResolvedValueOnce(response).mockResolvedValueOnce(
    new Response('{"event":"progress","value":"checking"}\n', { headers: { 'Content-Type': 'application/x-ndjson' } }),
  );
  vi.stubGlobal('fetch', fetchMock);
  const gateway = createAdvisorGateway(undefined, false, undefined, [], true);
  const receive = vi.fn();
  const signal = new AbortController().signal;
  expect(await gateway.send('Question', signal, receive)).toEqual({ kind: 'answer', text: 'تراكيب البيانات' });
  expect(fetchMock.mock.calls[0][0]).toBe('/api/v1/advisor/message/stream');
  expect(receive).toHaveBeenLastCalledWith({ event: 'content', value: 'تراكيب البيانات' });
  await expect(gateway.send('Another', signal, receive)).rejects.toThrow('Incomplete');
});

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

it('forwards one validated course context on each Advisor request', async () => {
  const identifier = 'b'.repeat(32);
  const fetchMock = vi.fn().mockResolvedValue({
    ok: true,
    json: async () => ({ conversation_id: identifier, kind: 'clarification', text: 'Which course?' }),
  });
  vi.stubGlobal('fetch', fetchMock);
  const gateway = createAdvisorGateway({ course_id: '0114150' });

  await gateway.send('What does this course cover?', new AbortController().signal);

  expect(JSON.parse(fetchMock.mock.calls[0][1].body)).toEqual({
    message: 'What does this course cover?',
    conversation_id: null,
    course_context: { course_id: '0114150' },
  });
});

it('forwards only the approved-source bundle and drops raw evidence fields', async () => {
  const identifier = 'c'.repeat(32);
  const approvedSources = {
    status: 'approved',
    course_id: '0114150',
    release_approved: true,
    source_use_authorized: true,
    independent_academic_review_approved: true,
    citations: [{
      course_id: '0114150', source_id: 'course-guide', source_title: 'Reviewed course guide',
      source_classification: 'approved project adaptation', document_version: '2024/2025',
      section: 'Course objectives', page: 2, excerpt: 'A reviewed course excerpt.',
    }],
  };
  const fetchMock = vi.fn().mockResolvedValue({
    ok: true,
    json: async () => ({
      conversation_id: identifier,
      kind: 'answer',
      text: 'Reviewed answer.',
      approved_sources: approvedSources,
      retrieved_evidence: 'PRIVATE EVIDENCE',
    }),
  });
  vi.stubGlobal('fetch', fetchMock);
  await expect(createAdvisorGateway().send('Course question', new AbortController().signal)).rejects.toThrow('Unexpected sources');
  const gateway = createAdvisorGateway(undefined, true);
  expect(await gateway.send('Course question', new AbortController().signal)).toEqual({
    kind: 'answer',
    text: 'Reviewed answer.',
    approved_sources: approvedSources,
  });
});

it('reads only an exact seven-digit course context from router state', () => {
  expect(readAdvisorCourseContext({ course_context: { course_id: '0114150' } }))
    .toEqual({ course_id: '0114150' });
  expect(readAdvisorCourseContext({ course_context: { course_id: '114150' } })).toBeUndefined();
  expect(readAdvisorCourseContext({ course_context: { course_id: '0114150', source_id: 'private' } }))
    .toBeUndefined();
  expect(readAdvisorCourseContext({ course_context: { course_id: 114150 } })).toBeUndefined();
});

it('opens messaging only when explicitly available, independently of academic publication', () => {
  expect(advisorMessaging({ status: 'configured', messaging: 'available', content_release: 'review_pending' })).toBe('available');
  expect(advisorMessaging({ status: 'configured', messaging: 'disabled', content_release: 'approved' })).toBe('disabled');
  expect(advisorMessaging({ status: 'unavailable', messaging: 'available' })).toBe('unavailable');
  expect(advisorMessaging({ status: 'configured' })).toBe('unavailable');
});

it('sends student-plan facts only through an opted-in gateway', async () => {
  const transport = vi.fn().mockResolvedValue({
    ok: true, json: async () => ({ conversation_id: 'c'.repeat(32), kind: 'answer', text: 'Safe guidance.' }),
  });
  vi.stubGlobal('fetch', transport);
  const signal = new AbortController().signal;
  await createAdvisorGateway().send('Which courses did I select?', signal);
  const plan = {
    completed_course_ids: ['0112120'], desired_course_ids: ['0112220'],
    academic_context: { exempted_course_ids: ['0120001'], completed_passed_credit_hours: 30 },
  };
  await createAdvisorGateway(undefined, false, plan).send('Which courses did I select?', signal);
  expect(JSON.parse(transport.mock.calls[0][1].body)).not.toHaveProperty('student_plan');
  expect(JSON.parse(transport.mock.calls[1][1].body).student_plan).toEqual(plan);
});


it('accepts only local course IDs announced by the protected readiness response', async () => {
  const courses = advisorLocalCourses({ academic_pilot_courses: ['0114150', '0101221'] });
  expect(courses).toEqual(['0114150', '0101221']);
  expect(advisorLocalCourses({ academic_pilot_courses: ['0114150', 'bad'] })).toEqual([]);
  const academic = { scope: 'local_pilot', course_id: '0101221' };
  const response = () => new Response(JSON.stringify({ kind: 'answer', text: 'Local example', conversation_id: 'fedcba9876543210fedcba9876543210', academic }));
  vi.stubGlobal('fetch', vi.fn().mockImplementation(async () => response()));
  const signal = new AbortController().signal;
  await expect(createAdvisorGateway(undefined, false, undefined, courses).send('Course question', signal))
    .resolves.toMatchObject({ academic });
  await expect(createAdvisorGateway(undefined, false, undefined, ['0114150']).send('Course question', signal))
    .rejects.toThrow('Unexpected academic display scope');
});
