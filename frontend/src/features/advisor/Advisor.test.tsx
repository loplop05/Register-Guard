// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import { Advisor, type AdvisorGateway } from './Advisor';
vi.mock('../../app/state/useAppState', () => ({ useAppState: () => ({ locale: 'en' }) }));
afterEach(cleanup);

it('shows only verified preview units and discards a cancelled response', async () => {
  const send: AdvisorGateway['send'] = (_message, signal, onEvent) => new Promise((_resolve, reject) => {
    signal.addEventListener('abort', () => reject(signal.reason), { once: true });
    onEvent?.({ event: 'content', value: 'Verified course' });
  });
  mount({ send, reset: vi.fn() });
  submit('Review my plan');
  expect(await screen.findByText('Verified course')).toBeTruthy();
  fireEvent.click(screen.getByRole('button', { name: 'Stop response' }));
  await waitFor(() => expect(screen.queryByText('Verified course')).toBeNull());
  expect(screen.queryByRole('alert')).toBeNull();
  expect(screen.getByRole('textbox')).toHaveProperty('value', 'Review my plan');
});
it('aborts an old snapshot and ignores its late content and completion', async () => {
  let oldSignal: AbortSignal | undefined;
  let receiveOld: Parameters<AdvisorGateway['send']>[2];
  let finishOld: ((reply: { kind: 'answer'; text: string }) => void) | undefined;
  const oldGateway: AdvisorGateway = {
    send: (_message, signal, onEvent) => {
      oldSignal = signal;
      receiveOld = onEvent;
      return new Promise(resolve => { finishOld = resolve; });
    },
    reset: vi.fn(),
  };
  const freshGateway: AdvisorGateway = {
    send: vi.fn().mockResolvedValue({ kind: 'answer', text: 'Fresh checked plan' }),
    reset: vi.fn(),
  };
  const view = render(<MemoryRouter><Advisor gateway={oldGateway}/></MemoryRouter>);
  submit('Review my old plan');
  view.rerender(<MemoryRouter><Advisor gateway={freshGateway}/></MemoryRouter>);
  expect(oldSignal?.aborted).toBe(true);
  receiveOld?.({ event: 'content', value: 'Stale course recommendation' });
  finishOld?.({ kind: 'answer', text: 'Stale course recommendation' });
  submit('Review my current plan');
  expect(await screen.findByText('Fresh checked plan')).toBeTruthy();
  expect(screen.queryByText('Stale course recommendation')).toBeNull();
  expect(screen.queryByText('Review my old plan')).toBeNull();
  expect(freshGateway.send).toHaveBeenCalledTimes(1);
});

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
function mount(gateway?: AdvisorGateway, selectedCourseId?: string) { render(<MemoryRouter><Advisor {...(gateway ? { gateway } : {})} {...(selectedCourseId ? { selectedCourseId } : {})}/></MemoryRouter>); }
function submit(question: string) { fireEvent.change(screen.getByLabelText('Your question'), { target: { value: question } }); fireEvent.click(screen.getByRole('button', { name: 'Send' })); }
it('fails closed without a live gateway', () => { mount(); expect(screen.getByText('Live advisor is not available yet.')).toBeTruthy(); expect((screen.getByRole('button', { name: 'Send' }) as HTMLButtonElement).disabled).toBe(true); expect(screen.getByRole('link', { name: 'How do I check eligibility?' }).getAttribute('href')).toBe('/workspace/planner'); });
it('shows clarification from a test-only gateway and accepts follow-up', async () => { const send = vi.fn().mockResolvedValueOnce({ kind: 'clarification', text: 'Please clarify.' }).mockResolvedValueOnce({ kind: 'review', text: 'Review needed.' }); mount({ send, reset: vi.fn().mockResolvedValue(undefined) }); submit('Test question'); expect(await screen.findByText('Please clarify.')).toBeTruthy(); submit('Test follow-up'); expect(await screen.findByText('Review needed.')).toBeTruthy(); expect(send).toHaveBeenCalledTimes(2); });
it('renders only a fully approved source bundle alongside an answer', async () => { mount({ send: vi.fn().mockResolvedValue({ kind: 'answer', text: 'Reviewed answer.', approved_sources: approvedSources }), reset: vi.fn().mockResolvedValue(undefined) }); submit('Course question'); expect(await screen.findByRole('heading', { name: 'Approved sources' })).toBeTruthy(); expect(screen.getByText('A reviewed course excerpt.')).toBeTruthy(); expect(screen.getByText(/0114150/)).toBeTruthy(); });
it('rejects approved sources for a different selected course', async () => { mount({ send: vi.fn().mockResolvedValue({ kind: 'answer', text: 'Mismatched answer.', approved_sources: approvedSources }), reset: vi.fn().mockResolvedValue(undefined) }, '0114151'); submit('Course question'); expect(await screen.findByRole('alert')).toBeTruthy(); expect(screen.queryByText('Mismatched answer.')).toBeNull(); expect(screen.queryByText('A reviewed course excerpt.')).toBeNull(); });
it('treats a null optional source bundle as no citations', async () => { mount({ send: vi.fn().mockResolvedValue({ kind: 'answer', text: 'Review is still pending.', approved_sources: null }), reset: vi.fn().mockResolvedValue(undefined) }); submit('Course question'); expect(await screen.findByText('Review is still pending.')).toBeTruthy(); expect(screen.queryByRole('heading', { name: 'Approved sources' })).toBeNull(); });
it('rejects an answer carrying an invalid source bundle', async () => { const invalidSources = { ...approvedSources, citations: [{ ...approvedSources.citations[0], raw_chunk: 'PRIVATE EVIDENCE' }] }; mount({ send: vi.fn().mockResolvedValue({ kind: 'answer', text: 'Uncited answer.', approved_sources: invalidSources }), reset: vi.fn().mockResolvedValue(undefined) }); submit('Course question'); expect(await screen.findByRole('alert')).toBeTruthy(); expect(screen.queryByText('Uncited answer.')).toBeNull(); expect(screen.queryByText('PRIVATE EVIDENCE')).toBeNull(); expect((screen.getByLabelText('Your question') as HTMLTextAreaElement).value).toBe('Course question'); });
it('rejects malformed responses and preserves the draft for retry', async () => { const send = vi.fn().mockResolvedValueOnce({ kind: 'eligible', text: 'Invalid' }).mockResolvedValueOnce({ kind: 'answer', text: 'Test only.' }); mount({ send, reset: vi.fn().mockResolvedValue(undefined) }); submit('Test question'); expect(await screen.findByRole('alert')).toBeTruthy(); expect((screen.getByLabelText('Your question') as HTMLTextAreaElement).value).toBe('Test question'); fireEvent.click(screen.getByRole('button', { name: 'Send' })); expect(await screen.findByText('Test only.')).toBeTruthy(); });
it('clears only after confirmation and gateway reset', async () => { const reset = vi.fn().mockResolvedValue(undefined); mount({ send: vi.fn().mockResolvedValue({ kind: 'answer', text: 'Test only.' }), reset }); submit('Test question'); await screen.findByText('Test only.'); fireEvent.click(screen.getByRole('button', { name: 'Clear conversation' })); fireEvent.click(screen.getByRole('button', { name: 'Cancel' })); expect(reset).not.toHaveBeenCalled(); fireEvent.click(screen.getByRole('button', { name: 'Clear conversation' })); const buttons = screen.getAllByRole('button', { name: 'Clear conversation' }); fireEvent.click(buttons[buttons.length - 1]); await waitFor(() => expect(screen.queryByText('Test only.')).toBeNull()); expect(reset).toHaveBeenCalledTimes(1); });


it('labels the loopback pilot separately and renders its exact source references', async () => {
  const academic = {
    scope: 'local_pilot', course_id: '0101221', course_title: 'Linear Algebra', operation: 'outcomes',
    language: 'ar', coverage: 'partial',
    sections: [{ text: 'Example outcome.', language: 'en', references: [1] }],
    pilot_references: [{ section: 'Learning outcomes', active_page: 4, recorded_original_pages: [2, 3] }],
  };
  const send = vi.fn().mockResolvedValue({ kind: 'answer', text: 'Course content.', academic });
  mount({ send, reset: vi.fn().mockResolvedValue(undefined) });
  submit('Course topic');
  expect(await screen.findByText('عرض داخلي محلي')).toBeTruthy();
  expect(screen.getByText(/Example outcome/).getAttribute('dir')).toBe('ltr');
  expect(screen.getByText(/صفحات المصدر الأصلي المسجلة/)).toBeTruthy();
  expect(screen.queryByRole('heading', { name: 'Approved sources' })).toBeNull();
});

it('rejects an academic answer referencing a source not in its pilot scope', async () => {
  const academic = {
    scope: 'local_pilot', course_id: '0114150', course_title: 'Professional Ethics', operation: 'topics',
    language: 'en', coverage: 'full',
    sections: [{ text: 'Invalid excerpt.', language: 'en', references: [2] }],
    pilot_references: [{ section: 'Course description', active_page: 1, recorded_original_page: 1 }],
  };
  const send = vi.fn().mockResolvedValue({ kind: 'answer', text: 'Course content.', academic });
  mount({ send, reset: vi.fn().mockResolvedValue(undefined) });
  submit('Course topic');
  expect(await screen.findByRole('alert')).toBeTruthy();
  expect(screen.queryByText('Invalid excerpt.')).toBeNull();
});
