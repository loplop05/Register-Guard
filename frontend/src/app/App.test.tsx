// @vitest-environment jsdom
import { afterEach, describe, expect, it } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { AppStateProvider } from './state/AppState';
import { App } from '../App';

afterEach(cleanup);
function renderAt(path: string) {
  return render(<MemoryRouter initialEntries={[path]}><AppStateProvider><App/></AppStateProvider></MemoryRouter>);
}

describe('shared application foundation', () => {
  it('renders the overview with DEMO labels and a fixed synthetic path', () => {
    renderAt('/workspace');
    expect(screen.getByRole('heading', { name: 'Planning workspace' })).toBeTruthy();
    expect(screen.getAllByText('0001001')).toHaveLength(2);
    expect(screen.getAllByText('DEMO').length).toBeGreaterThan(0);
    expect(screen.getByText(/No eligibility check has run/)).toBeTruthy();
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
});
