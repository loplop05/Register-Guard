// @vitest-environment jsdom
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { AppStateProvider } from './state/AppState';
import { App } from './App';

vi.mock('@xyflow/react', () => ({
  Background: () => null, Controls: () => null, Handle: () => null, MiniMap: () => null,
  ReactFlow: () => null, Position: { Left: 'left', Right: 'right' },
  MarkerType: { ArrowClosed: 'arrowclosed' },
}));

const catalog = {
  catalog_count: 1, data_source: 'project_reviewed_pilot', advisory_notice: 'Advisory only.',
  courses: [{
    course_id: '0420101', name_ar: 'العلوم العسكرية', credits: 3,
    category: 'university_required', review_status: 'verified',
    prerequisite_review_status: 'verified', prerequisite_coverage_complete: true, prerequisite_ids: [],
  }],
};

beforeEach(() => {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, json: async () => catalog }));
});
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

function openAt(path: string) {
  render(<MemoryRouter initialEntries={[path]}><AppStateProvider><App /></AppStateProvider></MemoryRouter>);
}

describe('shared navigation', () => {
  it('marks only the exact workspace route current and keeps details contextual', async () => {
    openAt('/workspace/tree');
    expect(screen.getByRole('link', { name: 'Course tree' }).getAttribute('aria-current')).toBe('page');
    expect(screen.getByRole('link', { name: 'Overview' }).hasAttribute('aria-current')).toBe(false);
    cleanup();
    openAt('/workspace/course/0420101');
    expect(await screen.findByText('0420101')).toBeTruthy();
    expect(screen.queryByRole('link', { name: 'Course details' })).toBeNull();
    expect(screen.getByRole('link', { name: 'Overview' }).hasAttribute('aria-current')).toBe(false);
  });

  it('opens Planning with two destinations and marks only its active child current', () => {
    openAt('/workspace/completed');
    const planning = screen.getByRole('button', { name: 'Planning' });
    expect(planning.getAttribute('aria-expanded')).toBe('false');
    expect(planning.className).toContain('active');
    fireEvent.click(planning);
    expect(planning.getAttribute('aria-expanded')).toBe('true');
    expect(screen.getByRole('link', { name: 'Completed courses' }).getAttribute('aria-current')).toBe('page');
    expect(screen.getByRole('link', { name: 'Semester planner' }).hasAttribute('aria-current')).toBe(false);
    fireEvent.click(planning);
    expect(planning.getAttribute('aria-expanded')).toBe('false');
    expect(screen.queryByRole('link', { name: 'Completed courses' })).toBeNull();
  });

  it('keeps More unselected when Results has its own wide link', () => {
    openAt('/workspace/results');
    expect(screen.getByRole('link', { name: 'Results' }).getAttribute('aria-current')).toBe('page');
    expect(screen.getByRole('button', { name: 'More' }).className).not.toContain('active');
  });

  it('closes a disclosure with Escape, returns focus, and closes on outside click', () => {
    openAt('/workspace');
    const more = screen.getByRole('button', { name: 'More' });
    fireEvent.click(more);
    expect(screen.getByRole('link', { name: 'How it works' })).toBeTruthy();
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(more.getAttribute('aria-expanded')).toBe('false');
    expect(document.activeElement).toBe(more);
    fireEvent.click(more);
    fireEvent.pointerDown(document.body);
    expect(more.getAttribute('aria-expanded')).toBe('false');
  });

  it('lists every workspace destination in the mobile disclosure and closes after navigation', async () => {
    openAt('/workspace');
    const button = screen.getByRole('button', { name: 'Menu' });
    fireEvent.click(button);
    const panel = document.getElementById('mobile-navigation');
    expect(panel).not.toBeNull();
    const links = within(panel!).getAllByRole('link');
    expect(links.map((link) => link.getAttribute('href'))).toEqual([
      '/workspace', '/workspace/tree', '/workspace/completed', '/workspace/planner',
      '/workspace/results', '/workspace/advisor', '/', '/how-it-works', '/about',
    ]);
    fireEvent.click(within(panel!).getByRole('link', { name: 'Completed courses' }));
    expect(await screen.findByRole('heading', { name: 'Completed courses' })).toBeTruthy();
    expect(button.getAttribute('aria-expanded')).toBe('false');
  });

  it('switches Arabic and RTL without leaving the route or losing navigation state', () => {
    openAt('/workspace/planner');
    fireEvent.click(screen.getByRole('button', { name: 'Planning' }));
    fireEvent.click(screen.getByRole('button', { name: 'العربية' }));
    expect(document.documentElement.dir).toBe('rtl');
    expect(document.documentElement.lang).toBe('ar');
    expect(screen.getByRole('button', { name: 'التخطيط' }).getAttribute('aria-expanded')).toBe('false');
    expect(screen.getByRole('button', { name: 'التخطيط' }).className).toContain('active');
    expect(screen.getByRole('heading', { name: 'مخطط المقررات' })).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: 'التخطيط' }));
    expect(screen.getByRole('link', { name: 'مخطط الفصل' }).getAttribute('aria-current')).toBe('page');
  });

  it('keeps public links available through its small-screen disclosure', () => {
    openAt('/');
    const button = screen.getByRole('button', { name: 'Menu' });
    fireEvent.click(button);
    const panel = document.getElementById('public-navigation');
    expect(within(panel!).getAllByRole('link').map((link) => link.getAttribute('href'))).toEqual([
      '/', '/how-it-works', '/workspace', '/about',
    ]);
  });
});
