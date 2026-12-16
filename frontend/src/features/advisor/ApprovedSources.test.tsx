// @vitest-environment jsdom
import { cleanup, render, screen } from '@testing-library/react';
import { afterEach, expect, it } from 'vitest';
import { ApprovedSources } from './ApprovedSources';

afterEach(cleanup);

const approved = {
  status: 'approved',
  course_id: '1234567',
  release_approved: true,
  source_use_authorized: true,
  independent_academic_review_approved: true,
  citations: [{
    course_id: '1234567', source_id: 'syllabus-2023', source_title: 'Reviewed course syllabus',
    source_classification: 'approved project adaptation', document_version: '2023/2024',
    section: 'Learning outcomes', page: 2, excerpt: 'Students compare classification methods.',
    url: 'https://university.example/course',
  }],
};

it('renders only an approved citation bundle with accessible source details', () => {
  const { container } = render(<ApprovedSources value={approved} locale="en"/>);
  expect(screen.getByRole('heading', { name: 'Approved sources' })).toBeTruthy();
  expect(screen.getByText('Students compare classification methods.')).toBeTruthy();
  expect(screen.getByText(/1234567/)).toBeTruthy();
  expect(screen.getByText(/Project document page/)).toBeTruthy();
  expect(screen.getByRole('link', { name: 'Open authorized source' }).getAttribute('href')).toBe('https://university.example/course');
  expect(container.querySelector('[dir="ltr"]')).toBeTruthy();
});

it('hides a whole bundle when a citation has a credential marker, private path, or cross-course ID', () => {
  const citation = approved.citations[0];
  const { rerender } = render(<ApprovedSources value={{ ...approved, citations: [
    citation, { ...citation, url: 'https://@university.example/course' },
  ] }}/>);
  expect(screen.getByRole('status')).toBeTruthy();
  rerender(<ApprovedSources value={{ ...approved, citations: [{ ...citation, excerpt: 'C:/private/source.pdf' }] }}/>);
  expect(screen.getByRole('status')).toBeTruthy();
  rerender(<ApprovedSources value={{ ...approved, citations: [{ ...citation, course_id: '7654321' }] }}/>);
  expect(screen.getByRole('status')).toBeTruthy();
});

it('hides citations unless all release gates are true and the schema is exact', () => {
  render(<ApprovedSources value={{ ...approved, source_use_authorized: false }} locale="ar"/>);
  expect(screen.getByRole('status').textContent).toBe('المصادر غير متاحة حتى اكتمال المراجعة.');
  expect(screen.queryByText('Students compare classification methods.')).toBeNull();
  cleanup();
  render(<ApprovedSources value={{ ...approved, private_path: 'C:/secret' }} locale="ar"/>);
  expect(screen.getByRole('status')).toBeTruthy();
  expect(screen.queryByText('Reviewed course syllabus')).toBeNull();
});

it('rejects unsafe links and unexpected raw evidence fields', () => {
  const badLink = { ...approved, citations: [{ ...approved.citations[0], url: 'javascript:alert(1)' }] };
  const { rerender } = render(<ApprovedSources value={badLink} locale="en"/>);
  expect(screen.getByRole('status')).toBeTruthy();
  rerender(<ApprovedSources value={{ ...approved, citations: [{ ...approved.citations[0], raw_chunk: 'internal text' }] }} locale="en"/>);
  expect(screen.getByRole('status')).toBeTruthy();
  expect(screen.queryByText('Students compare classification methods.')).toBeNull();
});

it('renders Arabic in RTL and keeps excerpts as text rather than HTML', () => {
  const bundle = { ...approved, citations: [{ ...approved.citations[0], excerpt: '<img src=x onerror=alert(1)>' }] };
  const { container } = render(<ApprovedSources value={bundle} locale="ar"/>);
  const section = container.querySelector('section');
  expect(section?.getAttribute('dir')).toBe('rtl');
  expect(screen.getByText('<img src=x onerror=alert(1)>')).toBeTruthy();
  expect(container.querySelector('img')).toBeNull();
});
