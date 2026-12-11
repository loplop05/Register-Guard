// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import { useEffect } from 'react';
import type { CatalogResponse } from '../../lib/contracts';
import { buildCourseEdges, filterCourses, getCourseConnections, prerequisiteCoverageLabel } from './courseTreeModel';
import { CourseTreePage } from './CourseTree';

const flowMock = vi.hoisted(() => ({ fitView: vi.fn() }));

vi.mock('@xyflow/react', () => ({
  Background: () => null,
  Controls: () => null,
  Handle: () => null,
  MiniMap: () => null,
  ReactFlow: ({ nodes, onInit }: { nodes: Array<{ id: string }>; onInit?: (flow: typeof flowMock) => void }) => {
    useEffect(() => onInit?.(flowMock), [onInit]);
    return <div data-testid="react-flow">{nodes.map((node) => <span key={node.id}>{node.id}</span>)}</div>;
  },
  MarkerType: { ArrowClosed: 'arrowclosed' },
  Position: { Left: 'left', Right: 'right' },
}));

const state = vi.hoisted(() => ({
  locale: 'en' as const,
  selection: { completed: [] as string[], desired: [] as string[] },
  academicRecord: { status: 'unknown' as const, context: {} },
  catalog: null as CatalogResponse | null,
  catalogError: null as string | null,
  catalogLoading: false,
  reloadCatalog: vi.fn(),
  addCompletedCourse: vi.fn(),
  removeCompletedCourse: vi.fn(),
  toggleDesired: vi.fn(),
}));
vi.mock('../../app/state/useAppState', () => ({ useAppState: () => state }));

const catalog: CatalogResponse = {
  catalog_count: 4,
  data_source: 'project_reviewed_pilot',
  advisory_notice: 'Advisory only.',
  courses: [
    { course_id: '0101101', name_ar: 'مقدمة', name_en: 'Introduction', credits: 3, category: 'Core', review_status: 'verified', prerequisite_review_status: 'verified', prerequisite_coverage_complete: true, prerequisite_ids: [] },
    { course_id: '0101102', name_ar: 'برمجة', name_en: null, credits: 3, category: 'Core', review_status: 'verified', prerequisite_review_status: 'verified', prerequisite_coverage_complete: true, prerequisite_ids: ['0101101'] },
    { course_id: '0101201', name_ar: 'تخصص', name_en: 'Specialization', credits: null, category: 'Major', review_status: 'needs_review', prerequisite_review_status: 'needs_review', prerequisite_coverage_complete: false, prerequisite_ids: ['0101102'] },
    { course_id: '0101301', name_ar: 'اختياري', name_en: null, credits: 3, category: 'Elective', review_status: 'verified', prerequisite_review_status: 'verified', prerequisite_coverage_complete: true, prerequisite_ids: [] },
  ],
};

function mount() {
  state.catalog = catalog;
  render(<MemoryRouter><CourseTreePage /></MemoryRouter>);
}

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
  state.catalog = null;
  state.catalogError = null;
  state.catalogLoading = false;
  state.selection = { completed: [], desired: [] };
});

it('shows a loading state while the catalog is being fetched', () => {
  state.catalogLoading = true;
  render(<MemoryRouter><CourseTreePage /></MemoryRouter>);
  expect(screen.getByText('Loading course tree…')).toBeTruthy();
});

it('shows the catalog error and exposes a retry action', () => {
  state.catalogError = 'Catalog unavailable';
  render(<MemoryRouter><CourseTreePage /></MemoryRouter>);
  expect(screen.getByText('Catalog unavailable')).toBeTruthy();
  fireEvent.click(screen.getByRole('button', { name: 'Retry' }));
  expect(state.reloadCatalog).toHaveBeenCalledOnce();
});

it('maps prerequisite IDs into prerequisite-to-dependent edges', () => {
  const edges = buildCourseEdges(catalog.courses);
  expect(edges.map(({ source, target }) => [source, target])).toEqual([
    ['0101101', '0101102'],
    ['0101102', '0101201'],
  ]);
  expect(edges[0].markerEnd).toBeTruthy();
  expect(getCourseConnections('0101102', catalog.courses)).toEqual({ prerequisites: ['0101101'], dependents: ['0101201'] });
  expect(getCourseConnections('0101301', catalog.courses)).toEqual({ prerequisites: [], dependents: [] });
});

it('uses the same incomplete-coverage wording across locales', () => {
  expect(prerequisiteCoverageLabel('en')).toBe('Prerequisite coverage needs review');
  expect(prerequisiteCoverageLabel('ar')).toBe('تغطية المتطلبات تحتاج مراجعة');
});

it('filters by ID, Arabic/English name, and category', () => {
  expect(filterCourses(catalog.courses, 'intro', 'all')).toHaveLength(1);
  expect(filterCourses(catalog.courses, 'مقدمة', 'all')).toHaveLength(1);
  expect(filterCourses(catalog.courses, '', 'Major')).toHaveLength(1);
});

it('shows real course facts and keeps selection actions on shared state', () => {
  mount();
  fireEvent.click(screen.getByRole('option', { name: /0101201/ }));
  expect(screen.getByText('Prerequisite coverage needs review')).toBeTruthy();
  expect(screen.getByText('Credits unavailable')).toBeTruthy();
  fireEvent.click(screen.getByRole('button', { name: 'Mark completed' }));
  fireEvent.click(screen.getByRole('button', { name: 'Add desired' }));
  expect(state.addCompletedCourse).toHaveBeenCalledWith('0101201');
  expect(state.toggleDesired).toHaveBeenCalledWith('0101201');
});

it('selects a course from the keyboard-accessible list', () => {
  mount();
  const option = screen.getByRole('option', { name: /0101201/ });
  option.focus();
  expect(document.activeElement).toBe(option);
  expect(option.getAttribute('aria-selected')).toBe('false');
});

it('fits the graph after reset renders the full catalog again', async () => {
  mount();
  fireEvent.change(screen.getByLabelText('Search'), { target: { value: '0101102' } });
  fireEvent.click(screen.getByRole('button', { name: 'Reset' }));
  await waitFor(() => expect(flowMock.fitView).toHaveBeenCalled());
});

it('searches the accessible list and preserves seven-digit IDs', () => {
  mount();
  fireEvent.change(screen.getByLabelText('Search'), { target: { value: '0101102' } });
  expect(screen.getByRole('option', { name: /0101102/ })).toBeTruthy();
  expect(screen.queryByRole('option', { name: /0101101/ })).toBeNull();
});

it('falls back to the Arabic name when English catalog data is unavailable', () => {
  mount();
  fireEvent.click(screen.getByRole('option', { name: /0101301/ }));
  expect(screen.getByRole('heading', { name: 'اختياري' })).toBeTruthy();
});
