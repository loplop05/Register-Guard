// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { Tutorial } from './Tutorial';
vi.mock('../../app/state/useAppState', () => ({ useAppState: () => ({ locale: 'en' }) }));
afterEach(cleanup);
function mount() { render(<MemoryRouter initialEntries={['/how-it-works']}><Routes><Route path="/how-it-works" element={<Tutorial/>}/><Route path="/workspace" element={<h1>Workspace target</h1>}/></Routes></MemoryRouter>); fireEvent.click(screen.getByRole('button', { name: 'Restart tutorial' })); }
function click(name: string) { fireEvent.click(screen.getByRole('button', { name })); }
it('walks forward and backward', () => { mount(); expect((screen.getByRole('button', { name: 'Back' }) as HTMLButtonElement).disabled).toBe(true); click('Next'); expect(screen.getByRole('heading', { name: 'Mark completed courses' })).toBeTruthy(); click('Back'); expect(screen.getByRole('heading', { name: 'Explore the course tree' })).toBeTruthy(); });
it('finishes, restarts and continues', () => { mount(); click('Next'); click('Next'); click('Next'); click('Finish'); expect(screen.getByText('You are ready to start planning.')).toBeTruthy(); click('Restart tutorial'); expect(screen.getByRole('heading', { name: 'Explore the course tree' })).toBeTruthy(); click('Next'); click('Next'); click('Next'); click('Finish'); click('Continue to workspace'); expect(screen.getByText('Workspace target')).toBeTruthy(); });
it('skips without a forced onboarding', () => { mount(); click('Skip tutorial'); expect(screen.getByText('Workspace target')).toBeTruthy(); });

it('keeps practice selection local and resets it on step change', () => { mount(); const choice = screen.getByRole('button', { name: 'Study plan' }); fireEvent.click(choice); expect(choice.getAttribute('aria-pressed')).toBe('true'); expect(screen.getByText('Example selected — practice only.')).toBeTruthy(); click('Next'); click('Back'); expect(screen.getByRole('button', { name: 'Study plan' }).getAttribute('aria-pressed')).toBe('false'); });
