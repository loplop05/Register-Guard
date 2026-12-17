// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, it } from 'vitest';
import { ThemeControl } from './ThemeControl';

afterEach(() => {
  cleanup();
  delete document.documentElement.dataset.theme;
  localStorage.removeItem('registerguard.theme');
});

it('applies and persists explicit appearance, then returns to the system preference', () => {
  render(<ThemeControl locale="en"/>);
  const select = screen.getByRole('combobox', { name: 'Appearance' }) as HTMLSelectElement;
  expect(select.value).toBe('system');

  fireEvent.change(select, { target: { value: 'dark' } });
  expect(document.documentElement.dataset.theme).toBe('dark');
  expect(localStorage.getItem('registerguard.theme')).toBe('dark');

  fireEvent.change(select, { target: { value: 'light' } });
  expect(document.documentElement.dataset.theme).toBe('light');
  expect(localStorage.getItem('registerguard.theme')).toBe('light');

  fireEvent.change(select, { target: { value: 'system' } });
  expect(document.documentElement.dataset.theme).toBeUndefined();
  expect(localStorage.getItem('registerguard.theme')).toBeNull();
});

it('uses the prepaint preference and localizes the accessible control', () => {
  document.documentElement.dataset.theme = 'dark';
  render(<ThemeControl locale="ar"/>);
  expect((screen.getByRole('combobox', { name: 'المظهر' }) as HTMLSelectElement).value).toBe('dark');
  expect(screen.getByRole('option', { name: 'حسب النظام' })).toBeTruthy();
});
