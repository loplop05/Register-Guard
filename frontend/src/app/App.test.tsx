// @vitest-environment jsdom
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { AppStateProvider } from './state/AppState';
import { App } from './App';

vi.mock('@xyflow/react', () => ({
  Background: () => null,
  Controls: () => null,
  Handle: () => null,
  MiniMap: () => null,
  ReactFlow: ({ nodes }: { nodes: Array<{ id: string }> }) => <div>{nodes.map((node) => <span key={node.id}>{node.id}</span>)}</div>,
  Position: { Left: 'left', Right: 'right' },
  MarkerType: { ArrowClosed: 'arrowclosed' },
}));

const catalog = { catalog_count: 1, data_source: 'project_reviewed_pilot', advisory_notice: 'Advisory only.', courses: [{ course_id: '0420101', name_ar: 'العلوم العسكرية', credits: 3, category: 'university_required', review_status: 'verified', prerequisite_review_status: 'verified', prerequisite_coverage_complete: true, prerequisite_ids: [] }] };

let advisorReadiness: unknown;

beforeEach(() => {
  advisorReadiness = { status: 'configured', content_release: 'review_pending', messaging: 'available' };
  vi.stubGlobal('fetch', vi.fn(async (input: RequestInfo | URL) => {
    const path = String(input);
    const body = path.endsWith('/advisor/readiness')
      ? advisorReadiness
      : path.endsWith('/advisor/message')
        ? { conversation_id: 'a'.repeat(32), kind: 'clarification', text: 'Please clarify.' }
        : catalog;
    return { ok: true, json: async () => body };
  }));
});
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
function renderAt(path: string, state?: unknown) {
  return render(<MemoryRouter initialEntries={[{ pathname: path, state }]}><AppStateProvider><App/></AppStateProvider></MemoryRouter>);
}

describe('shared application foundation', () => {
  it('renders catalog data returned by the service', async () => {
    renderAt('/workspace');
    expect(screen.getByRole('heading', { name: 'Planning workspace' })).toBeTruthy();
    expect(await screen.findByText('العلوم العسكرية')).toBeTruthy();
    expect(screen.getByText('0420101')).toBeTruthy();
    expect(screen.getByText('1')).toBeTruthy();
  });

  it('switches language and document direction without changing the route', async () => {
    renderAt('/about');
    fireEvent.click(screen.getByRole('button', { name: 'العربية' }));
    expect(await screen.findByRole('heading', { name: 'حول الأداة وحدودها' })).toBeTruthy();
    expect(document.documentElement.dir).toBe('rtl');
    expect(document.documentElement.lang).toBe('ar');
  });

  it('renders Khaled public screens in the public shell', () => {
    renderAt('/');
    expect(screen.getByRole('heading', { name: 'Your next semester, without the guesswork.' })).toBeTruthy();
    expect(screen.getByRole('navigation', { name: 'Public navigation' })).toBeTruthy();
    expect(screen.queryByRole('navigation', { name: 'Primary navigation' })).toBeNull();

    cleanup();
    renderAt('/how-it-works');
    expect(screen.getByRole('heading', { name: 'Learn to plan your semester' })).toBeTruthy();
  });

  it('connects the course tree, completed courses, and course details through shared state', async () => {
    renderAt('/workspace/tree');
    expect(await screen.findByRole('heading', { name: 'Course tree' })).toBeTruthy();
    const search = screen.getByRole('textbox', { name: 'Search all courses' });
    fireEvent.change(search, { target: { value: '0420101' } });
    fireEvent.keyDown(search, { key: 'Enter' });
    fireEvent.click(screen.getByRole('button', { name: 'Mark completed' }));

    fireEvent.click(screen.getByRole('button', { name: 'Planning' }));
    fireEvent.click(screen.getByRole('link', { name: 'Completed courses' }));
    expect(await screen.findByRole('heading', { name: 'Completed courses' })).toBeTruthy();
    fireEvent.click(screen.getAllByRole('link', { name: 'Details' })[0]);
    expect(await screen.findByText('Completed in your plan')).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: 'Back' }));
    expect(await screen.findByRole('heading', { name: 'Completed courses' })).toBeTruthy();
  });

  it('keeps course details directly addressable and connects the advisor composer', async () => {
    renderAt('/workspace/course/0420101');
    expect(await screen.findByText('COURSE DETAILS')).toBeTruthy();
    expect(screen.getByText('0420101')).toBeTruthy();
    expect(screen.queryByRole('link', { name: /Course details/ })).toBeNull();

    cleanup();
    renderAt('/workspace/advisor', { course_context: { course_id: '0420101' } });
    expect(screen.getByRole('heading', { name: 'Ask RegisterGuard' })).toBeTruthy();
    expect(await screen.findByText('Messaging is available.')).toBeTruthy();
    expect(screen.getByText(/Academic content and citations are awaiting review/)).toBeTruthy();
    fireEvent.change(screen.getByLabelText('Your question'), { target: { value: 'What topics does 0420101 cover?' } });
    expect(screen.getByRole('button', { name: 'Send' })).toHaveProperty('disabled', false);
    fireEvent.click(screen.getByRole('button', { name: 'Send' }));
    expect(await screen.findByText('Please clarify.')).toBeTruthy();
    const messageCall = vi.mocked(fetch).mock.calls.find(([input]) => String(input).endsWith('/advisor/message'));
    expect(JSON.parse(messageCall?.[1]?.body as string).course_context).toEqual({ course_id: '0420101' });
    expect(screen.queryByText(/RegisterGuard:/)).toBeNull();
  });

  it('keeps the Advisor disabled when operators have left messaging off', async () => {
    advisorReadiness = { status: 'configured', content_release: 'review_pending', messaging: 'disabled' };
    renderAt('/workspace/advisor');
    expect(screen.getByRole('button', { name: 'Send' })).toHaveProperty('disabled', true);
    expect(await screen.findByText('Live messaging is disabled.')).toBeTruthy();
    expect(vi.mocked(fetch).mock.calls.some(([url]) => String(url).endsWith('/advisor/message'))).toBe(false);
  });

  it('keeps the mobile menu closed until requested', () => {
    renderAt('/workspace');
    expect(screen.getByRole('navigation', { name: 'Primary navigation' })).toBeTruthy();
    expect(screen.getByRole('button', { name: 'Menu' }).getAttribute('aria-expanded')).toBe('false');
  });
});
