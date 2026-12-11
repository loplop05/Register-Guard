// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { Landing } from './Landing';
const state = vi.hoisted(() => ({ locale: 'en' as 'en' | 'ar' }));
vi.mock('../../app/state/useAppState', () => ({ useAppState: () => state }));
afterEach(() => { cleanup(); state.locale = 'en'; });
function mount() { return render(<MemoryRouter><Routes><Route path="/" element={<Landing/>}/><Route path="/workspace" element={<h1>Workspace target</h1>}/><Route path="/how-it-works" element={<h1>Tutorial target</h1>}/></Routes></MemoryRouter>); }
it('navigates to workspace', () => { mount(); fireEvent.click(screen.getByRole('button', { name: 'Start planning' })); expect(screen.getByText('Workspace target')).toBeTruthy(); });
it('navigates to tutorial', () => { mount(); fireEvent.click(screen.getByRole('button', { name: 'How it works' })); expect(screen.getByText('Tutorial target')).toBeTruthy(); });
it('renders Arabic RTL and the advisory boundary', () => { state.locale = 'ar'; const { container } = mount(); expect(container.querySelector('[dir="rtl"]')).toBeTruthy(); expect(screen.getByText(/ليست نظام تسجيل رسمي/)).toBeTruthy(); });
