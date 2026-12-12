// @vitest-environment jsdom
import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import type { BrowserAuditResult, CatalogResponse } from '../../lib/contracts';
import { AppStateProvider } from './AppState';
import { useAppState } from './useAppState';

const apiMocks = vi.hoisted(() => ({
  getCatalog: vi.fn(),
  checkEligibility: vi.fn(),
}));

vi.mock('../../lib/apiClient', () => ({ apiClient: apiMocks }));

const catalog: CatalogResponse = {
  courses: [],
  catalog_count: 0,
  data_source: 'project_reviewed_pilot',
  advisory_notice: 'Advisory only.',
};

const result: BrowserAuditResult = {
  checks: [{ course_id: '0420101', status: 'needs_review', reason: 'Rule review is pending.', missing_prerequisites: [], unmet_conditions: [] }],
  alternatives: [],
  advisory_notice: 'Advisory only.',
  data_source: 'project_reviewed_pilot',
};

function StateProbe() {
  const state = useAppState();
  return <>
    <output data-testid="state">{JSON.stringify({
      selection: state.selection,
      revision: state.selectionRevision,
      record: state.academicRecord,
      fresh: state.isAuditResultFresh,
      result: state.auditResult,
    })}</output>
    <button onClick={() => state.addCompletedCourse('0420101')}>Add completed</button>
    <button onClick={() => state.removeCompletedCourse('0420101')}>Remove completed</button>
    <button onClick={() => state.setCompletedCourses(['0142492', '0142492', 'bad'])}>Replace completed</button>
    <button onClick={() => state.removeCompletedCourse('0142492')}>Remove replaced course</button>
    <button onClick={() => state.toggleDesired('0420101')}>Toggle desired</button>
    <button onClick={() => state.setAcademicContext({ exempted_course_ids: ['0142492'] })}>Set context</button>
    <button onClick={() => state.checkEligibility('Check current selection')}>Check</button>
  </>;
}

function readState() {
  return JSON.parse(screen.getByTestId('state').textContent || '{}') as {
    selection: { completed: string[]; desired: string[] };
    revision: number;
    record: { status: string; context: Record<string, unknown> };
    fresh: boolean;
    result: BrowserAuditResult | null;
  };
}

function mount() {
  render(<AppStateProvider><StateProbe /></AppStateProvider>);
}

beforeEach(() => {
  apiMocks.getCatalog.mockResolvedValue(catalog);
  apiMocks.checkEligibility.mockResolvedValue(result);
});

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});

it('shares completed-course add, remove, replace, and desired-selection actions', () => {
  mount();
  expect(readState().record.status).toBe('unknown');
  fireEvent.click(screen.getByRole('button', { name: 'Add completed' }));
  expect(readState().selection.completed).toEqual(['0420101']);
  fireEvent.click(screen.getByRole('button', { name: 'Remove completed' }));
  expect(readState().selection.completed).toEqual([]);
  fireEvent.click(screen.getByRole('button', { name: 'Add completed' }));
  fireEvent.click(screen.getByRole('button', { name: 'Toggle desired' }));
  expect(readState().selection).toEqual({ completed: [], desired: ['0420101'] });
  fireEvent.click(screen.getByRole('button', { name: 'Replace completed' }));
  expect(readState().selection).toEqual({ completed: ['0142492'], desired: ['0420101'] });
  fireEvent.click(screen.getByRole('button', { name: 'Remove replaced course' }));
  expect(readState().selection.completed).toEqual([]);
});

it('marks results stale when shared inputs change and sends the API field names', async () => {
  mount();
  await act(async () => { await Promise.resolve(); });
  fireEvent.click(screen.getByRole('button', { name: 'Toggle desired' }));
  fireEvent.click(screen.getByRole('button', { name: 'Check' }));
  await waitFor(() => expect(readState().fresh).toBe(true));
  expect(apiMocks.checkEligibility).toHaveBeenLastCalledWith({
    completed_course_ids: [],
    desired_course_ids: ['0420101'],
    message: 'Check current selection',
  });

  fireEvent.click(screen.getByRole('button', { name: 'Set context' }));
  expect(readState().fresh).toBe(false);
  expect(readState().record.status).toBe('user_entered');
  fireEvent.click(screen.getByRole('button', { name: 'Check' }));
  await waitFor(() => expect(readState().fresh).toBe(true));
  expect(apiMocks.checkEligibility).toHaveBeenLastCalledWith({
    completed_course_ids: [],
    desired_course_ids: ['0420101'],
    message: 'Check current selection',
    academic_context: { exempted_course_ids: ['0142492'] },
  });
});

it('ignores a response that arrives after the shared inputs have changed', async () => {
  let resolveRequest: ((value: BrowserAuditResult) => void) | undefined;
  apiMocks.checkEligibility.mockReturnValue(new Promise((resolve) => {
    resolveRequest = resolve;
  }));
  mount();
  fireEvent.click(screen.getByRole('button', { name: 'Toggle desired' }));
  fireEvent.click(screen.getByRole('button', { name: 'Check' }));
  fireEvent.click(screen.getByRole('button', { name: 'Add completed' }));

  await act(async () => {
    resolveRequest?.(result);
  });
  await waitFor(() => expect(readState().result).toBeNull());
  expect(readState().fresh).toBe(false);
});
