// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import type { CatalogResponse } from '../../lib/contracts';
import { CompletedCoursesPage } from './CompletedCourses';
import { courseName } from '../course-tree/courseTreeModel';
import { sortCourses } from './completedModel';

const state = vi.hoisted(() => ({
  locale: 'en' as const,
  selection: { completed: ['0101201'], desired: [] as string[] },
  catalog: null as CatalogResponse | null,
  catalogError: null as string | null,
  catalogLoading: false,
  reloadCatalog: vi.fn(),
  addCompletedCourse: vi.fn(),
  removeCompletedCourse: vi.fn(),
}));
vi.mock('../../app/state/useAppState', () => ({ useAppState: () => state }));

const catalog: CatalogResponse = {
  catalog_count: 3,
  data_source: 'project_reviewed_pilot',
  advisory_notice: 'Advisory only.',
  courses: [
    { course_id: '0101101', name_ar: 'مقدمة', name_en: 'Introduction', credits: 3, category: 'Core', review_status: 'verified', prerequisite_review_status: 'verified', prerequisite_coverage_complete: true, prerequisite_ids: [] },
    { course_id: '0101102', name_ar: 'برمجة', name_en: null, credits: 3, category: 'Core', review_status: 'verified', prerequisite_review_status: 'verified', prerequisite_coverage_complete: true, prerequisite_ids: ['0101101'] },
    { course_id: '0101201', name_ar: 'تخصص', name_en: 'Specialization', credits: null, category: 'Major', review_status: 'needs_review', prerequisite_review_status: 'needs_review', prerequisite_coverage_complete: false, prerequisite_ids: ['0101102'] },
  ],
};

function mount() {
  state.catalog = catalog;
  render(<MemoryRouter><CompletedCoursesPage /></MemoryRouter>);
}

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
  state.catalog = null;
  state.catalogError = null;
  state.catalogLoading = false;
  state.selection = { completed: ['0101201'], desired: [] };
});

it('sorts courses and falls back to Arabic when English is unavailable', () => {
  expect(courseName(catalog.courses[1], 'en')).toBe('برمجة');
  expect(sortCourses(catalog.courses, 'id', 'en').map((course) => course.course_id)).toEqual(['0101101', '0101102', '0101201']);
});

it('adds selected catalog courses through shared state', () => {
  mount();
  fireEvent.click(screen.getByRole('checkbox', { name: /0101101/ }));
  fireEvent.click(screen.getByRole('button', { name: 'Add 1' }));
  expect(state.addCompletedCourse).toHaveBeenCalledWith('0101101');
});

it('removes a completed course and offers undo', () => {
  mount();
  fireEvent.click(screen.getByRole('button', { name: 'Remove' }));
  expect(state.removeCompletedCourse).toHaveBeenCalledWith('0101201');
  fireEvent.click(screen.getByRole('button', { name: 'Undo' }));
  expect(state.addCompletedCourse).toHaveBeenCalledWith('0101201');
});

it('does not undo over a newer desired selection', () => {
  mount();
  fireEvent.click(screen.getByRole('button', { name: 'Remove' }));
  state.selection.desired.push('0101201');
  fireEvent.click(screen.getByRole('button', { name: 'Undo' }));
  expect(state.addCompletedCourse).not.toHaveBeenCalled();
  expect(screen.getByText('Undo skipped because this desired selection changed.')).toBeTruthy();
});

it('filters the available catalog by search', () => {
  mount();
  fireEvent.change(screen.getByLabelText('Search'), { target: { value: '0101102' } });
  expect(screen.getByRole('checkbox', { name: /0101102/ })).toBeTruthy();
  expect(screen.queryByRole('checkbox', { name: /0101101/ })).toBeNull();
});

it('shows loading and retry states', () => {
  state.catalogLoading = true;
  render(<MemoryRouter><CompletedCoursesPage /></MemoryRouter>);
  expect(screen.getByText('Loading courses…')).toBeTruthy();
  cleanup();
  state.catalogLoading = false;
  state.catalogError = 'Catalog unavailable';
  render(<MemoryRouter><CompletedCoursesPage /></MemoryRouter>);
  fireEvent.click(screen.getByRole('button', { name: 'Retry' }));
  expect(state.reloadCatalog).toHaveBeenCalledOnce();
});
