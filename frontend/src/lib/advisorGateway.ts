import type { AdvisorGateway, AdvisorReply } from '../features/advisor/Advisor';
import type { AcademicContext } from './contracts';

type AdvisorWireReply = AdvisorReply & { conversation_id: string };
export type AdvisorProgress = { event: 'progress' | 'content'; value: string };

async function readAdvisorStream(response: Response, onEvent: (event: AdvisorProgress) => void): Promise<AdvisorWireReply> {
  if (!response.body || !response.headers.get('content-type')?.startsWith('application/x-ndjson')) {
    throw new Error('Invalid Advisor stream.');
  }
  const reader = response.body.pipeThrough(new TextDecoderStream('utf-8', { fatal: true })).getReader();
  let buffer = '';
  let result: AdvisorWireReply | undefined;
  let total = 0;
  try {
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      total += value.length;
      if (total > 128_000) throw new Error('Oversized Advisor stream.');
      buffer += value;
      const frames = buffer.split('\n');
      buffer = frames.pop() ?? '';
      for (const frame of frames) {
        const event = JSON.parse(frame);
        if (result || !event || Object.keys(event).length !== 2) throw new Error('Invalid Advisor event.');
        if (event.event === 'done') {
          result = event.value;
        } else if (event.event === 'progress' && ['checking', 'provider'].includes(event.value)) {
          onEvent(event);
        } else if (event.event === 'content' && typeof event.value === 'string' && event.value.trim() && event.value.length <= 16000) {
          onEvent(event);
        } else {
          throw new Error('Advisor stream interrupted.');
        }
      }
    }
    if (buffer || !result) throw new Error('Incomplete Advisor response.');
    return result;
  } finally {
    await reader.cancel().catch(() => undefined);
    reader.releaseLock();
  }
}
export type AdvisorCourseContext = { course_id: string };
export type AdvisorStudentPlan = {
  completed_course_ids: string[];
  desired_course_ids: string[];
  academic_context?: AcademicContext;
};

const COURSE_ID_PATTERN = /^[0-9]{7}$/;

export function readAdvisorCourseContext(state: unknown): AdvisorCourseContext | undefined {
  if (!state || typeof state !== 'object' || !('course_context' in state)) return undefined;
  const context = (state as { course_context?: unknown }).course_context;
  if (!context || typeof context !== 'object') return undefined;
  const fields = Object.keys(context);
  const courseId = (context as { course_id?: unknown }).course_id;
  if (fields.length !== 1 || fields[0] !== 'course_id'
    || typeof courseId !== 'string' || !COURSE_ID_PATTERN.test(courseId)) return undefined;
  return { course_id: courseId };
}

export type AdvisorMessaging = 'loading' | 'unavailable' | 'missing_configuration' | 'disabled' | 'access_required' | 'available';

export function advisorMessaging(value: unknown): AdvisorMessaging {
  if (!value || typeof value !== 'object') return 'unavailable';
  const readiness = value as Record<string, unknown>;
  switch (readiness.messaging) {
    case 'available':
      return readiness.status === 'configured' ? 'available' : 'unavailable';
    case 'missing_configuration':
    case 'access_required':
    case 'disabled':
      return readiness.messaging;
    default:
      return 'unavailable';
  }
}

export function advisorLocalCourses(value: unknown): string[] {
  if (!value || typeof value !== 'object') return [];
  if ('academic_pilot_courses' in value) {
    const ids = value.academic_pilot_courses;
    return Array.isArray(ids) && ids.length <= 61 && ids.every(id => typeof id === 'string' && COURSE_ID_PATTERN.test(id))
      ? [...new Set(ids)] : [];
  }
  return 'academic_pilot' in value && typeof value.academic_pilot === 'string' && COURSE_ID_PATTERN.test(value.academic_pilot)
    ? [value.academic_pilot] : [];
}

export function createAdvisorGateway(courseContext?: AdvisorCourseContext, releaseApproved = false, studentPlan?: AdvisorStudentPlan, localAcademicCourses: readonly string[] = [], streaming = false): AdvisorGateway {
  let conversationId: string | null = null;
  const safeCourseContext = courseContext && COURSE_ID_PATTERN.test(courseContext.course_id)
    ? { course_id: courseContext.course_id }
    : undefined;
  return {
    async send(message, signal, onEvent) {
      const receive = streaming ? onEvent : undefined;
      const previous = conversationId;
      if (receive) conversationId = null;
      const response = await fetch(receive ? '/api/v1/advisor/message/stream' : '/api/v1/advisor/message', {
        method: 'POST',
        headers: { Accept: 'application/json', 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message,
          conversation_id: previous,
          ...(safeCourseContext ? { course_context: safeCourseContext } : {}),
          ...(studentPlan ? { student_plan: studentPlan } : {}),
        }),
        signal: AbortSignal.any([signal, AbortSignal.timeout(35_000)]),
      });
      if (!response.ok) {
        if (response.status === 410) conversationId = null;
        throw new Error('Advisor request failed.');
      }
      const payload = receive ? await readAdvisorStream(response, receive) : await response.json() as AdvisorWireReply;
      signal.throwIfAborted();
      if (!/^[0-9a-f]{32}$/.test(payload.conversation_id)) throw new Error('Invalid conversation.');
      if (!releaseApproved && Object.prototype.hasOwnProperty.call(payload, 'approved_sources')) {
        throw new Error('Unexpected sources.');
      }
      if (payload.academic && (payload.academic.scope === 'local_pilot' ? !localAcademicCourses.includes(payload.academic.course_id)
        : payload.academic.scope !== 'released' || !releaseApproved)) {
        throw new Error('Unexpected academic display scope.');
      }
      conversationId = payload.conversation_id;
      return {
        kind: payload.kind,
        text: payload.text,
        ...(Object.prototype.hasOwnProperty.call(payload, 'academic') ? { academic: payload.academic } : {}),
        ...(Object.prototype.hasOwnProperty.call(payload, 'approved_sources')
          ? { approved_sources: payload.approved_sources }
          : {}),
      };
    },
    async reset() {
      const previous = conversationId;
      if (previous) {
        const response = await fetch('/api/v1/advisor/reset', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ conversation_id: previous }),
          signal: AbortSignal.timeout(10_000),
        });
        if (!response.ok) throw new Error('Could not clear conversation.');
      }
      conversationId = null;
    },
  };
}
