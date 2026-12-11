// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import type { CatalogResponse } from '../../lib/contracts';
import { CourseDetailsPage } from './CourseDetails';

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
  catalog_count: 3,
  data_source: 'project_reviewed_pilot',
  advisory_notice: 'Advisory only.',
  courses: [
    { course_id: '0101101', name_ar: 'مقدمة', name_en: 'Introduction', credits: 3, category: 'Core', review_status: 'verified', prerequisite_review_status: 'verified', prerequisite_coverage_complete: true, prerequisite_ids: [] },
    { course_id: '0101102', name_ar: 'برمجة', name_en: null, credits: 3, category: 'Core', review_status: 'verified', prerequisite_review_status: 'verified', prerequisite_coverage_complete: true, prerequisite_ids: ['0101101'] },
    { course_id: '0101201', name_ar: 'تخصص', name_en: 'Specialization', credits: null, category: 'Major', review_status: 'needs_review', prerequisite_review_status: 'needs_review', prerequisite_coverage_complete: false, prerequisite_ids: ['0101102'] },
  ],
};

function mount(path = '/workspace/course/0101201') {
  state.catalog = catalog;
  render(<MemoryRouter initialEntries={[path]}><Routes><Route path="/workspace/course/:courseId" element={<CourseDetailsPage />} /></Routes></MemoryRouter>);
}

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
  state.catalog = null;
  state.catalogError = null;
  state.catalogLoading = false;
  state.selection = { completed: [], desired: [] };
  state.academicRecord = { status: 'unknown', context: {} };
});

it('resolves a real catalog course and shows direct relationships', () => {
  mount();
  expect(screen.getByRole('heading', { name: 'Specialization' })).toBeTruthy();
  expect(screen.getByText('Prerequisite coverage needs review')).toBeTruthy();
  expect(screen.getByText('0101102')).toBeTruthy();
  expect(screen.getByText('Credits unavailable')).toBeTruthy();
  expect(screen.getByRole('button', { name: 'Back' })).toBeTruthy();
  expect(screen.getByRole('link', { name: /Open course tree/ }).getAttribute('href')).toBe('/workspace/tree');
});

it('uses shared selection actions without calculating eligibility', () => {
  mount();
  fireEvent.click(screen.getByRole('button', { name: 'Mark completed' }));
  fireEvent.click(screen.getByRole('button', { name: 'Add desired' }));
  expect(state.addCompletedCourse).toHaveBeenCalledWith('0101201');
  expect(state.toggleDesired).toHaveBeenCalledWith('0101201');
  expect(screen.getByText('Catalog facts only. This view does not calculate eligibility or enrollment.')).toBeTruthy();
});

it('handles unknown course IDs and retryable catalog errors', () => {
  mount('/workspace/course/9999999');
  expect(screen.getByRole('heading', { name: 'Course not found' })).toBeTruthy();
  cleanup();
  state.catalog = null;
  state.catalogError = 'Catalog unavailable';
  render(<MemoryRouter initialEntries={['/workspace/course/0101201']}><Routes><Route path="/workspace/course/:courseId" element={<CourseDetailsPage />} /></Routes></MemoryRouter>);
  fireEvent.click(screen.getByRole('button', { name: 'Retry' }));
  expect(state.reloadCatalog).toHaveBeenCalledOnce();
});

it('shows loading state before the catalog is available', () => {
  state.catalogLoading = true;
  render(<MemoryRouter initialEntries={['/workspace/course/0101201']}><Routes><Route path="/workspace/course/:courseId" element={<CourseDetailsPage />} /></Routes></MemoryRouter>);
  expect(screen.getByText('Loading course details…')).toBeTruthy();
});
