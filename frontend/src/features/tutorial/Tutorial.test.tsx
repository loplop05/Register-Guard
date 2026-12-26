// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { Tutorial } from './Tutorial';

const app = vi.hoisted(() => ({
  locale: 'en' as 'en' | 'ar',
  completed: ['0000001'],
  desired: ['0000002'],
  result: { courseId: '0000002', status: 'needs_review' },
}));
vi.mock('../../app/state/useAppState', () => ({ useAppState: () => app }));

afterEach(() => { cleanup(); app.locale = 'en'; });

function mount() {
  return render(<MemoryRouter initialEntries={['/how-it-works']}><Routes>
    <Route path="/how-it-works" element={<Tutorial />} />
    <Route path="/workspace" element={<h1>Workspace target</h1>} />
    <Route path="/workspace/tree" element={<h1>Tree target</h1>} />
    <Route path="/workspace/completed" element={<h1>Completed target</h1>} />
    <Route path="/workspace/planner" element={<h1>Planner target</h1>} />
    <Route path="/workspace/advisor" element={<h1>Advisor target</h1>} />
    <Route path="/about" element={<h1>About target</h1>} />
  </Routes></MemoryRouter>);
}

function click(name: string) { fireEvent.click(screen.getByRole('button', { name })); }

it('shows six steps and moves forward and backward with focusable headings', async () => {
  mount();
  expect(screen.getByRole('list', { name: 'Tutorial progress' }).querySelectorAll('li')).toHaveLength(6);
  expect(screen.getAllByRole('status')[0].textContent).toContain('Step 1 of 6');
  expect((screen.getByRole('button', { name: 'Back' }) as HTMLButtonElement).disabled).toBe(true);
  click('Next');
  expect(screen.getByRole('heading', { name: 'Mark completed courses' })).toBeTruthy();
  await vi.waitFor(() => expect(document.activeElement).toBe(screen.getByRole('heading', { name: 'Mark completed courses' })));
  expect(screen.getByRole('list', { name: 'Tutorial progress' }).querySelectorAll('[aria-current="step"]')).toHaveLength(1);
  click('Back');
  expect(screen.getByRole('heading', { name: 'Explore the course tree' })).toBeTruthy();
});

it('finishes, restarts and continues to the workspace', () => {
  mount();
  for (let index = 0; index < 5; index += 1) click('Next');
  expect(screen.getByRole('heading', { name: 'Finish and enter the workspace' })).toBeTruthy();
  click('Finish tutorial');
  expect(screen.getByRole('heading', { name: 'You are ready to start planning.' })).toBeTruthy();
  click('Restart tutorial');
  expect(screen.getByRole('heading', { name: 'Explore the course tree' })).toBeTruthy();
  for (let index = 0; index < 5; index += 1) click('Next');
  click('Finish tutorial');
  click('Open workspace');
  expect(screen.getByText('Workspace target')).toBeTruthy();
});

it('skips directly to the workspace without saving tutorial completion', () => {
  mount();
  click('Skip to workspace');
  expect(screen.getByText('Workspace target')).toBeTruthy();
});

it('keeps tutorial practice local and preserves real app selections and results', () => {
  mount();
  const initial = JSON.stringify({ completed: app.completed, desired: app.desired, result: app.result });
  const practice = screen.getByRole('button', { name: 'Curriculum overview' });
  fireEvent.click(practice);
  expect(practice.getAttribute('aria-pressed')).toBe('true');
  expect(screen.getByText('Practice item highlighted. Your workspace selections are unchanged.')).toBeTruthy();
  expect(JSON.stringify({ completed: app.completed, desired: app.desired, result: app.result })).toBe(initial);
  click('Next');
  click('Back');
  expect(screen.getByRole('button', { name: 'Curriculum overview' }).getAttribute('aria-pressed')).toBe('false');
  expect(JSON.stringify({ completed: app.completed, desired: app.desired, result: app.result })).toBe(initial);
});

it('links tutorial steps to real routes and distinguishes messaging from academic release', () => {
  mount();
  fireEvent.click(screen.getByRole('link', { name: 'Open the course tree' }));
  expect(screen.getByText('Tree target')).toBeTruthy();
  cleanup();
  mount();
  for (let index = 0; index < 4; index += 1) click('Next');
  expect(screen.getByText(/Messaging requires an enabled service and authorized access/)).toBeTruthy();
  expect(screen.getByText(/Academic answers and citations follow their separate review and release permissions/)).toBeTruthy();
  expect(screen.getByText(/cannot override Core results/)).toBeTruthy();
  fireEvent.click(screen.getByRole('link', { name: 'View the Advisor area' }));
  expect(screen.getByText('Advisor target')).toBeTruthy();
});

it('uses the application locale for Arabic text and RTL direction', () => {
  app.locale = 'ar';
  const { container } = mount();
  expect(container.querySelector('[dir="rtl"]')).toBeTruthy();
  expect(screen.getByRole('heading', { name: 'تعلّم التخطيط لفصلك الدراسي' })).toBeTruthy();
  expect(screen.getByRole('list', { name: 'تقدّم الدليل' }).querySelectorAll('li')).toHaveLength(6);
  click('التالي');
  expect(screen.getByRole('heading', { name: 'حدّد المقررات المكتملة' })).toBeTruthy();
});

it('links to About and limitations from the guide', () => {
  mount();
  fireEvent.click(screen.getByRole('link', { name: 'Help and limitations' }));
  expect(screen.getByText('About target')).toBeTruthy();
});
