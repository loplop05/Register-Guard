// @vitest-environment jsdom
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { AppStateProvider } from './state/AppState';
import { App } from './App';

const catalog = { catalog_count: 1, data_source: 'project_reviewed_pilot', advisory_notice: 'Advisory only.', courses: [{ course_id: '0420101', name_ar: 'العلوم العسكرية', credits: 3, category: 'university_required', review_status: 'verified', prerequisite_review_status: 'verified', prerequisite_coverage_complete: true, prerequisite_ids: [] }] };

beforeEach(() => {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, json: async () => catalog }));
});
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
function renderAt(path: string) {
  return render(<MemoryRouter initialEntries={[path]}><AppStateProvider><App/></AppStateProvider></MemoryRouter>);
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

  it('keeps teammate routes as named placeholders in the shared router', () => {
    renderAt('/workspace/tree');
    expect(screen.getByRole('heading', { name: 'Course tree' })).toBeTruthy();
    expect(screen.getByText(/reserved for Abdullah/)).toBeTruthy();
  });

  it('keeps course details directly addressable without putting it in primary navigation', () => {
    renderAt('/workspace/course/0420101');
    expect(screen.getByRole('heading', { name: 'Course details' })).toBeTruthy();
    expect(screen.getByText('0420101')).toBeTruthy();
    expect(screen.queryByRole('link', { name: /Course details/ })).toBeNull();
  });

  it('renders the desktop navigation without a mobile menu toggle', () => {
    renderAt('/workspace');
    expect(screen.getByRole('navigation')).toBeTruthy();
    expect(screen.queryByRole('button', { name: 'Open navigation' })).toBeNull();
  });
});
