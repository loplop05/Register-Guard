// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { App } from '../../app/App';
import { AppStateProvider } from '../../app/state/AppState';
import { validateAuditResult } from '../../lib/validateAuditResult';

vi.mock('@xyflow/react', () => ({
  Background: () => null, Controls: () => null, Handle: () => null, MiniMap: () => null,
  ReactFlow: () => null, Position: { Left: 'left', Right: 'right' },
  MarkerType: { ArrowClosed: 'arrowclosed' },
}));

const catalog = {
  catalog_count: 1, data_source: 'project_reviewed_pilot', advisory_notice: 'Advisory only.',
  courses: [{ course_id: '0420101', name_ar: 'العلوم العسكرية', name_en: 'Military Science',
    credits: 3, category: 'university_required', review_status: 'verified',
    prerequisite_review_status: 'verified', prerequisite_coverage_complete: true, prerequisite_ids: [] }],
};
const result = {
  data_source: 'project_reviewed_pilot', advisory_notice: 'Advisory only.', alternatives: [],
  checks: [{ course_id: '0420101', status: 'needs_review', reason: 'Final-semester status is unknown.',
    missing_prerequisites: [], unmet_conditions: [{ code: 'final_semester', status: 'unknown', reason: 'Final-semester status is unknown.' }] }],
};

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

describe('planner to results', () => {
  it('sends desired courses and optional facts to Core and shows its status', async () => {
    const fetchMock = vi.fn().mockImplementation(async (path: string) => ({
      ok: true, json: async () => path === '/api/v1/catalog' ? catalog : result,
    }));
    vi.stubGlobal('fetch', fetchMock);
    render(<MemoryRouter initialEntries={['/workspace/planner']}><AppStateProvider><App/></AppStateProvider></MemoryRouter>);

    expect(await screen.findByRole('heading', { name: 'Course planner' })).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: 'Add' }));
    fireEvent.change(screen.getByRole('spinbutton', { name: 'Completed and passed credit hours' }), { target: { value: '90' } });
    fireEvent.click(screen.getByRole('button', { name: 'Check eligibility' }));

    expect(await screen.findByRole('heading', { name: 'Eligibility results' })).toBeTruthy();
    expect(screen.getByText('Needs review')).toBeTruthy();
    expect(screen.getAllByText('Final-semester status is unknown.', { selector: 'span' })).toHaveLength(2);
    const request = fetchMock.mock.calls.find(([path]) => path === '/api/v1/eligibility/check');
    expect(request).toBeTruthy();
    expect(JSON.parse(request![1].body)).toMatchObject({
      desired_course_ids: ['0420101'], completed_course_ids: [],
      academic_context: { completed_passed_credit_hours: 90 },
    });
  });

  it('localizes known Core reasons and the advisory notice in Arabic results', async () => {
    const arabicResult = {
      ...result,
      advisory_notice: 'Advisory only. This project-reviewed pilot catalog is not official registration policy and does not check seats or timetable fit.',
      checks: [{
        course_id: '0420101', status: 'ineligible',
        reason: 'Missing verified prerequisite: 0101101.',
        missing_prerequisites: ['0101101'],
        unmet_conditions: [{ code: 'missing_prerequisite', status: 'failed', reason: 'Missing verified prerequisite: 0101101.' }],
      }],
      alternatives: [{ course_id: '0420101', reason: 'Verified course currently eligible under the pilot catalog rules.' }],
    };
    vi.stubGlobal('fetch', vi.fn().mockImplementation(async (path: string) => ({
      ok: true, json: async () => path === '/api/v1/catalog' ? catalog : arabicResult,
    })));
    render(<MemoryRouter initialEntries={['/workspace/planner']}><AppStateProvider><App/></AppStateProvider></MemoryRouter>);

    fireEvent.click(await screen.findByRole('button', { name: 'العربية' }));
    fireEvent.click(screen.getByRole('button', { name: 'إضافة' }));
    fireEvent.click(screen.getByRole('button', { name: 'فحص الأهلية' }));

    expect(await screen.findByRole('heading', { name: 'نتائج الفحص' })).toBeTruthy();
    const prerequisiteReasons = screen.getAllByText((_, element) =>
      element?.tagName === 'SPAN' && element.textContent?.includes('المتطلب السابق الموثق غير مستوفى') === true,
    );
    expect(prerequisiteReasons).toHaveLength(2);
    expect(prerequisiteReasons[0].getAttribute('lang')).toBe('ar');
    expect(screen.getByText('المقرر مستوفٍ حاليًا وفق قواعد الخطة التجريبية المراجعة.')).toBeTruthy();
    expect(screen.getByText('للإرشاد فقط. هذا فهرس تجريبي راجعه المشروع، وليس سياسة تسجيل رسمية، ولا يتحقق من توفر المقاعد أو ملاءمة الجدول.')).toBeTruthy();
  });

  it('rejects incomplete and mismatched Core responses', () => {
    expect(validateAuditResult(result, ['0420101'])).toBe(true);
    expect(validateAuditResult({ ...result, checks: [] }, ['0420101'])).toBe(false);
    expect(validateAuditResult({ ...result, checks: [{ ...result.checks[0], status: 'eligible', unmet_conditions: undefined }] }, ['0420101'])).toBe(false);
    expect(validateAuditResult({ ...result, checks: [{ ...result.checks[0], course_id: '9999999' }] }, ['0420101'])).toBe(false);
  });

  it.each(['0420101', '0101101', '0101221'])('returns from course %s to the same results', async (courseId) => {
    const linkedCourses = [
      { ...catalog.courses[0], course_id: '0101101', name_en: 'First prerequisite' },
      { ...catalog.courses[0], course_id: '0101221', name_en: 'Suggested alternative' },
    ];
    const expandedCatalog = { ...catalog, catalog_count: 3, courses: [...catalog.courses, ...linkedCourses] };
    const expandedResult = {
      ...result,
      checks: [{ ...result.checks[0], missing_prerequisites: ['0101101'] }],
      alternatives: [{ course_id: '0101221', reason: 'A course to consider.' }],
    };
    vi.stubGlobal('fetch', vi.fn().mockImplementation(async (path: string) => ({
      ok: true, json: async () => path === '/api/v1/catalog' ? expandedCatalog : expandedResult,
    })));
    render(<MemoryRouter initialEntries={['/workspace/planner']}><AppStateProvider><App/></AppStateProvider></MemoryRouter>);

    const addButtons = await screen.findAllByRole('button', { name: 'Add' });
    const militaryScience = addButtons.find((button) => button.parentElement?.textContent?.includes('0420101'));
    expect(militaryScience).toBeDefined();
    fireEvent.click(militaryScience!);
    fireEvent.click(screen.getByRole('button', { name: 'Check eligibility' }));
    await screen.findByRole('heading', { name: 'Eligibility results' });
    const detailsLink = screen.getAllByRole('link').find((link) => link.getAttribute('href') === `/workspace/course/${courseId}`);
    expect(detailsLink).toBeDefined();
    fireEvent.click(detailsLink!);
    fireEvent.click(await screen.findByRole('button', { name: 'Back' }));

    expect(await screen.findByRole('heading', { name: 'Eligibility results' })).toBeTruthy();
    expect(screen.getByText('Needs review')).toBeTruthy();
  });

  it('hides a result when the plan changes', async () => {
    vi.stubGlobal('fetch', vi.fn().mockImplementation(async (path: string) => ({
      ok: true, json: async () => path === '/api/v1/catalog' ? catalog : result,
    })));
    render(<MemoryRouter initialEntries={['/workspace/planner']}><AppStateProvider><App/></AppStateProvider></MemoryRouter>);
    await screen.findByRole('button', { name: 'Add' });
    fireEvent.click(screen.getByRole('button', { name: 'Add' }));
    fireEvent.click(screen.getByRole('button', { name: 'Check eligibility' }));
    await screen.findByRole('heading', { name: 'Eligibility results' });
    fireEvent.click(screen.getByRole('link', { name: 'Edit plan' }));
    fireEvent.click(screen.getAllByRole('button', { name: 'Remove' })[0]);
    fireEvent.click(screen.getByRole('button', { name: 'Planning' }));
    fireEvent.click(screen.getByRole('link', { name: 'Results' }));
    await waitFor(() => expect(screen.getByRole('heading', { name: 'No current results to show' })).toBeTruthy());
  });
});
