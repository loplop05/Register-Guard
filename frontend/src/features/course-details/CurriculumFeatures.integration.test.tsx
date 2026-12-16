// @vitest-environment jsdom
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Link, Route, Routes } from 'react-router-dom';
import { expect, it, vi } from 'vitest';
import { AppStateProvider } from '../../app/state/AppState';
import type { CatalogResponse } from '../../lib/contracts';
import { CourseTreePage } from '../course-tree/CourseTree';
import { CompletedCoursesPage } from '../completed/CompletedCourses';
import { CourseDetailsPage } from './CourseDetails';

vi.mock('@xyflow/react', () => ({
  Background: () => null,
  Controls: () => null,
  Handle: () => null,
  MiniMap: () => null,
  ReactFlow: ({ nodes }: { nodes: Array<{ id: string }> }) => <div>{nodes.map((node) => <span key={node.id}>{node.id}</span>)}</div>,
  Position: { Left: 'left', Right: 'right' },
  MarkerType: { ArrowClosed: 'arrowclosed' },
}));

const catalog = vi.hoisted<CatalogResponse>(() => ({
  catalog_count: 2,
  data_source: 'project_reviewed_pilot',
  advisory_notice: 'Advisory only.',
  courses: [
    { course_id: '0101101', name_ar: 'مقدمة', name_en: 'Introduction', credits: 3, category: 'Core', review_status: 'verified', prerequisite_review_status: 'verified', prerequisite_coverage_complete: true, prerequisite_ids: [] },
    { course_id: '0101102', name_ar: 'برمجة', name_en: null, credits: 3, category: 'Core', review_status: 'verified', prerequisite_review_status: 'verified', prerequisite_coverage_complete: true, prerequisite_ids: ['0101101'] },
  ],
}));

vi.mock('../../lib/apiClient', () => ({ apiClient: { getCatalog: vi.fn().mockResolvedValue(catalog) } }));

it('keeps one completed selection synchronized from S04 to S05 and S09', async () => {
  render(<AppStateProvider><MemoryRouter initialEntries={['/workspace/tree']}><nav><Link to="/workspace/completed">Go completed</Link></nav><Routes>
    <Route path="/workspace/tree" element={<CourseTreePage />} />
    <Route path="/workspace/completed" element={<CompletedCoursesPage />} />
    <Route path="/workspace/course/:courseId" element={<CourseDetailsPage />} />
  </Routes></MemoryRouter></AppStateProvider>);

  await screen.findByText('Course tree');
  const search = screen.getByRole('textbox', { name: 'Search all courses' });
  fireEvent.change(search, { target: { value: '0101102' } });
  fireEvent.keyDown(search, { key: 'Enter' });
  fireEvent.click(screen.getByRole('button', { name: 'Mark completed' }));
  fireEvent.click(screen.getByRole('link', { name: 'Go completed' }));
  await screen.findByText('Completed courses');
  expect(screen.getByText('0101102')).toBeTruthy();
  fireEvent.click(screen.getAllByRole('link', { name: 'Details' })[0]);
  await waitFor(() => expect(screen.getByRole('heading', { name: 'برمجة' })).toBeTruthy());
  expect(screen.getByText('Completed in your plan')).toBeTruthy();
});
