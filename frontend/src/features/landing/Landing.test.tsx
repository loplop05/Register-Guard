// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { Landing } from './Landing';

const app = vi.hoisted(() => ({
  locale: 'en' as 'en' | 'ar',
  completed: ['0000001'],
  desired: ['0000002'],
  result: { courseId: '0000002', status: 'needs_review' },
}));
vi.mock('../../app/state/useAppState', () => ({ useAppState: () => app }));

afterEach(() => { cleanup(); app.locale = 'en'; });

function mount() {
  return render(<MemoryRouter><Routes>
    <Route path="/" element={<Landing />} />
    <Route path="/workspace" element={<h1>Workspace target</h1>} />
    <Route path="/workspace/tree" element={<h1>Course tree target</h1>} />
    <Route path="/workspace/completed" element={<h1>Completed courses target</h1>} />
    <Route path="/workspace/planner" element={<h1>Planner target</h1>} />
    <Route path="/workspace/results" element={<h1>Results target</h1>} />
    <Route path="/workspace/advisor" element={<h1>Advisor target</h1>} />
    <Route path="/about" element={<h1>About target</h1>} />
    <Route path="/how-it-works" element={<h1>Tutorial target</h1>} />
  </Routes></MemoryRouter>);
}

it('renders the landing story and clearly labels the illustrative course tree', () => {
  mount();
  expect(screen.getByRole('heading', { name: 'Your next semester, without the guesswork.' })).toBeTruthy();
  expect(screen.getByText(/Illustrative course-tree layout/)).toBeTruthy();
  expect(screen.getByText(/deterministic Core alone sets course eligibility/)).toBeTruthy();
});

it('navigates from the primary and guide actions', () => {
  mount();
  fireEvent.click(screen.getAllByRole('button', { name: 'Start planning' })[0]);
  expect(screen.getByText('Workspace target')).toBeTruthy();
  cleanup();
  mount();
  fireEvent.click(screen.getAllByRole('button', { name: 'Explore the user guide' })[0]);
  expect(screen.getByText('Tutorial target')).toBeTruthy();
});

it('links each product feature to its existing workspace route without replacing app state', () => {
  mount();
  const initial = JSON.stringify({ completed: app.completed, desired: app.desired, result: app.result });
  const links = [
    ['Interactive course tree', 'Course tree target'],
    ['Completed courses', 'Completed courses target'],
    ['Semester planner', 'Planner target'],
    ['Eligibility results', 'Results target'],
    ['AI academic advisor', 'Advisor target'],
  ];
  for (const [label, target] of links) {
    cleanup();
    mount();
    fireEvent.click(screen.getByRole('link', { name: new RegExp(label) }));
    expect(screen.getByText(target)).toBeTruthy();
    expect(JSON.stringify({ completed: app.completed, desired: app.desired, result: app.result })).toBe(initial);
  }
});

it('keeps the page readable in Arabic and states the advisory boundary', () => {
  app.locale = 'ar';
  const { container } = mount();
  expect(container.querySelector('[dir="rtl"]')).toBeTruthy();
  expect(screen.getByRole('heading', { name: 'خطّط لفصلك القادم بوضوح أكبر.' })).toBeTruthy();
  expect(screen.getByText(/ليس سياسة تسجيل جامعية معتمدة/)).toBeTruthy();
});

it('navigates to the existing About and limitations route', () => {
  mount();
  fireEvent.click(screen.getAllByRole('link', { name: 'Read scope and limitations' })[0]);
  expect(screen.getByText('About target')).toBeTruthy();
});
