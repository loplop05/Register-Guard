// @vitest-environment jsdom
// @ts-expect-error Node built-in typings are intentionally excluded from the frontend app build.
import { readFileSync } from 'node:fs';
import { afterEach, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom';
import { useEffect } from 'react';
import type { Node } from '@xyflow/react';
import type { BrowserAuditResult, CatalogCourse, CatalogResponse, Locale } from '../../lib/contracts';
import { buildCourseEdges, COURSE_NODE_HEIGHT, COURSE_NODE_WIDTH, courseName, filterCourses, getCourseConnections, layoutCourses, partitionCourses, prerequisiteCoverageLabel } from './courseTreeModel';
import { CourseTreePage } from './CourseTree';

const flowMock = vi.hoisted(() => ({ fitView: vi.fn(), setCenter: vi.fn() }));
const graphNodes = vi.hoisted(() => vi.fn());

vi.mock('@xyflow/react', () => ({
  Background: () => null,
  Controls: () => null,
  Handle: () => null,
  MiniMap: () => null,
  ReactFlow: ({ nodes, edges, onInit, onNodeClick }: {
    nodes: Array<Node & { data?: { selected?: boolean; completed?: boolean; desired?: boolean; highlighted?: boolean; dimmed?: boolean; onCompleted?: (id: string) => void; onDesired?: (id: string) => void; onHover?: (id: string | null) => void; onKeyboardFocus?: (id: string | null) => void } }>;
    edges: Array<{ source: string; target: string; className?: string }>;
    onInit?: (flow: typeof flowMock) => void;
    onNodeClick?: (event: unknown, node: { id: string }) => void;
  }) => {
    graphNodes(nodes);
    useEffect(() => onInit?.(flowMock), [onInit]);
    return <div data-testid="react-flow" data-edge-count={edges.length}>
      {edges.map((edge) => <i data-testid="flow-edge" data-source={edge.source} data-target={edge.target} data-edge-class={edge.className} key={`${edge.source}-${edge.target}`} />)}
      {nodes.map((node) => <div data-testid={`flow-node-${node.id}`} data-course-id={node.id} data-x={node.position.x} data-y={node.position.y} data-dimmed={node.data?.dimmed} data-highlighted={node.data?.highlighted} key={node.id} onMouseEnter={() => node.data?.onHover?.(node.id)} onMouseLeave={() => node.data?.onHover?.(null)}>
        <button type="button" aria-label={node.id} aria-pressed={node.data?.selected ?? false} onFocus={() => node.data?.onKeyboardFocus?.(node.id)} onBlur={() => node.data?.onKeyboardFocus?.(null)} onClick={() => onNodeClick?.({}, node)}>{node.id}</button>
        <input type="checkbox" aria-label={`Completed: ${node.id}`} checked={node.data?.completed ?? false} onChange={() => node.data?.onCompleted?.(node.id)} />
        <button type="button" aria-label={`Desired: ${node.id}`} aria-pressed={node.data?.desired ?? false} onClick={() => node.data?.onDesired?.(node.id)}>Desired</button>
      </div>)}
    </div>;
  },
  MarkerType: { ArrowClosed: 'arrowclosed' },
  Position: { Left: 'left', Right: 'right', Top: 'top', Bottom: 'bottom' },
}));

const state = vi.hoisted(() => ({
  locale: 'en' as Locale,
  selection: { completed: [] as string[], desired: [] as string[] },
  selectionRevision: 0,
  auditResult: null as BrowserAuditResult | null,
  isAuditResultFresh: false,
  academicRecord: { status: 'unknown' as const, context: {} },
  catalog: null as CatalogResponse | null,
  catalogError: null as string | null,
  catalogLoading: false,
  reloadCatalog: vi.fn(),
  addCompletedCourse: vi.fn(),
  removeCompletedCourse: vi.fn(),
  toggleDesired: vi.fn(),
}));
vi.mock('../../app/state/useAppState', () => ({ useAppState: () => state }));

const fixture: CatalogResponse = {
  catalog_count: 8,
  data_source: 'project_reviewed_pilot',
  advisory_notice: 'Advisory only.',
  courses: [
    { course_id: '0101101', name_ar: 'مقدمة', name_en: 'Introduction', credits: 3, category: 'college_required', review_status: 'verified', prerequisite_review_status: 'verified', prerequisite_coverage_complete: true, prerequisite_ids: [] },
    { course_id: '0101102', name_ar: 'برمجة', name_en: 'Programming', credits: 3, category: 'major_family_required', review_status: 'verified', prerequisite_review_status: 'verified', prerequisite_coverage_complete: true, prerequisite_ids: ['0101101'] },
    { course_id: '0101201', name_ar: 'تخصص', name_en: 'Specialization', credits: null, category: 'major_required', review_status: 'needs_review', prerequisite_review_status: 'needs_review', prerequisite_coverage_complete: false, prerequisite_ids: ['0101102'] },
    { course_id: '0101401', name_ar: 'اختياري تخصص', name_en: 'Major elective', credits: 3, category: 'major_elective', review_status: 'verified', prerequisite_review_status: 'verified', prerequisite_coverage_complete: true, prerequisite_ids: ['0101102'] },
    { course_id: '0120001', name_ar: 'حاسوب استدراكي', name_en: null, credits: 0, category: 'remedial', review_status: 'verified', prerequisite_review_status: 'verified', prerequisite_coverage_complete: true, prerequisite_ids: [] },
    { course_id: '0101501', name_ar: 'مساند', name_en: 'Supporting', credits: 3, category: 'supporting_required', review_status: 'verified', prerequisite_review_status: 'verified', prerequisite_coverage_complete: true, prerequisite_ids: [] },
    { course_id: '0420115', name_ar: 'عربي', name_en: null, credits: 3, category: 'university_required', review_status: 'verified', prerequisite_review_status: 'verified', prerequisite_coverage_complete: true, prerequisite_ids: ['0120001'] },
    { course_id: '0420172', name_ar: 'ثقافة رقمية', name_en: null, credits: 3, category: 'university_elective', review_status: 'verified', prerequisite_review_status: 'verified', prerequisite_coverage_complete: true, prerequisite_ids: ['0120001'] },
  ],
};

const readRows = (path: string): string[][] => (readFileSync(new URL(path, import.meta.url), 'utf8') as string).replace(/^\uFEFF/, '').trim().split(/\r?\n/).slice(1).map((line: string) => line.split(','));

function readActualPlan(): CatalogCourse[] {
  const courseRows = readRows('../../../../data/plan/courses.csv');
  const prerequisiteRows = readRows('../../../../data/plan/prerequisites.csv');
  expect(courseRows.every((row) => row.length === 8)).toBe(true);
  expect(prerequisiteRows.every((row) => row.length === 4)).toBe(true);
  const prerequisites = new Map<string, string[]>();
  prerequisiteRows.forEach(([courseId, requiredCourseId]) => prerequisites.set(courseId, [...(prerequisites.get(courseId) ?? []), requiredCourseId]));
  return courseRows.map(([course_id, name_ar, credits, category, review_status, , prerequisite_review_status, coverage]) => ({
    course_id,
    name_ar,
    name_en: null,
    credits: Number(credits),
    category,
    review_status: review_status as CatalogCourse['review_status'],
    prerequisite_review_status: prerequisite_review_status as CatalogCourse['prerequisite_review_status'],
    prerequisite_coverage_complete: coverage === 'true',
    prerequisite_ids: prerequisites.get(course_id) ?? [],
  }));
}

function mount(catalog = fixture) {
  state.catalog = catalog;
  return render(<MemoryRouter><CourseTreePage /></MemoryRouter>);
}

it('requests fullscreen on the study region that contains its own exit control', async () => {
  mount();
  const region = screen.getByRole('region', { name: 'Recorded prerequisite tree' });
  const requestFullscreen = vi.fn().mockResolvedValue(undefined);
  Object.defineProperty(region, 'requestFullscreen', { value: requestFullscreen });
  fireEvent.click(within(region).getByRole('button', { name: 'Full screen' }));
  await waitFor(() => expect(requestFullscreen).toHaveBeenCalledOnce());
});

it('supplies node and handle measurements on mount and after switching to RTL', () => {
  const page = mount();
  const assertGeometry = (source: string, target: string) => {
    const [nodes] = graphNodes.mock.lastCall!;
    expect(nodes.length).toBeGreaterThan(0);
    for (const node of nodes) {
      expect(node.measured).toEqual({ width: COURSE_NODE_WIDTH, height: COURSE_NODE_HEIGHT });
      expect(node.handles).toEqual([
        expect.objectContaining({ type: 'source', position: source }),
        expect.objectContaining({ type: 'target', position: target }),
      ]);
    }
  };
  assertGeometry('right', 'left');
  state.locale = 'ar';
  page.rerender(<MemoryRouter><CourseTreePage /></MemoryRouter>);
  assertGeometry('left', 'right');
});

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
  state.locale = 'en';
  state.selection = { completed: [], desired: [] };
  state.selectionRevision = 0;
  state.auditResult = null;
  state.isAuditResultFresh = false;
  state.academicRecord = { status: 'unknown', context: {} };
  state.catalog = null;
  state.catalogError = null;
  state.catalogLoading = false;
});

it('partitions the real 2023/2024 catalog into the exact 45/16 views', () => {
  const actual = readActualPlan();
  const result = partitionCourses(actual);
  const ids = (items: CatalogCourse[]) => items.map((course) => course.course_id).sort();
  const expectedUniversityRequired = ['0420101', '0420115', '0420123', '0420151', '0420171', '0420241', '0420261'];
  const expectedUniversityElective = ['0420112', '0420134', '0420142', '0420155', '0420172', '0420201', '0420253', '0420341', '0420392'];
  const expectedMajorElective = ['0142337', '0142338', '0142339', '0142410', '0142411', '0142431', '0142450', '0142451', '0142453'];
  const expectedRemedial = ['0120001', '0420001', '0420002'];
  const allViewIds = [...ids(result.studyPlan), ...ids(result.universityCourses)];

  expect(actual).toHaveLength(61);
  expect(result.studyPlan).toHaveLength(45);
  expect(result.universityRequired).toHaveLength(7);
  expect(result.universityElective).toHaveLength(9);
  expect(result.universityCourses).toHaveLength(16);
  expect(result.unclassified).toHaveLength(0);
  expect(new Set(allViewIds).size).toBe(61);
  expect(allViewIds).toEqual(ids(actual));
  expect(ids(result.universityRequired)).toEqual(expectedUniversityRequired.sort());
  expect(ids(result.universityElective)).toEqual(expectedUniversityElective.sort());
  expect(ids(result.studyPlan.filter((course) => course.category === 'major_elective'))).toEqual(expectedMajorElective.sort());
  expect(ids(result.studyPlan.filter((course) => course.category === 'remedial'))).toEqual(expectedRemedial.sort());
  expect(result.universityCourses.some((course) => course.category === 'major_elective')).toBe(false);
});

it('represents all 37 real links as 34 study-plan edges plus three cross-view references', () => {
  const actual = readActualPlan();
  const { studyPlan, universityCourses } = partitionCourses(actual);
  const studyIds = new Set(studyPlan.map((course) => course.course_id));
  const universityIds = new Set(universityCourses.map((course) => course.course_id));
  const rows = readRows('../../../../data/plan/prerequisites.csv');
  const expected = rows.map(([dependent, prerequisite]) => `${prerequisite}>${dependent}`).sort();
  const graphEdges = buildCourseEdges(studyPlan).map((edge) => `${edge.source}>${edge.target}`).sort();
  const crossView = actual.flatMap((dependent) => dependent.prerequisite_ids.flatMap((prerequisite) => {
    const sourceInStudy = studyIds.has(prerequisite);
    const targetInStudy = studyIds.has(dependent.course_id);
    return sourceInStudy !== targetInStudy ? [`${prerequisite}>${dependent.course_id}`] : [];
  })).sort();
  const universityInternal = actual.flatMap((dependent) => dependent.prerequisite_ids.filter((prerequisite) => universityIds.has(prerequisite) && universityIds.has(dependent.course_id)).map((prerequisite) => `${prerequisite}>${dependent.course_id}`));

  expect(expected).toHaveLength(37);
  expect(graphEdges).toHaveLength(34);
  expect(crossView).toEqual(['0120001>0420172', '0420001>0420115', '0420002>0420123']);
  expect(universityInternal).toHaveLength(0);
  expect([...graphEdges, ...crossView].sort()).toEqual(expected);
});

it('lays prerequisites to the left of dependents in stable, non-overlapping layers', () => {
  const courses = fixture.courses.filter((course) => course.category !== 'university_required' && course.category !== 'university_elective');
  const edges = buildCourseEdges(courses);
  const positions = layoutCourses(courses);
  const byId = new Map(positions.map(({ id, position }) => [id, position]));
  expect(layoutCourses([...courses].reverse()).sort((first, second) => first.id.localeCompare(second.id)))
    .toEqual(positions.sort((first, second) => first.id.localeCompare(second.id)));
  edges.forEach(({ source, target }) => expect(byId.get(source)!.x).toBeLessThan(byId.get(target)!.x));
  const boxes = [...byId.values()];
  expect(boxes.every((position, index) => boxes.slice(index + 1).every((other) =>
    position.x + COURSE_NODE_WIDTH <= other.x || other.x + COURSE_NODE_WIDTH <= position.x
    || position.y + COURSE_NODE_HEIGHT <= other.y || other.y + COURSE_NODE_HEIGHT <= position.y))).toBe(true);
});

it('shows one full study-plan canvas with directed arrows before course selection', () => {
  mount();
  expect(screen.getByRole('heading', { name: 'Course tree' })).toBeTruthy();
  expect(screen.getByRole('button', { name: /Study Plan/ }).getAttribute('aria-pressed')).toBe('true');
  expect(screen.getByTestId('react-flow').getAttribute('data-edge-count')).toBe('3');
  expect(screen.getAllByTestId(/^flow-node-/)).toHaveLength(6);
  expect(screen.getAllByTestId('flow-edge').map((edge) => `${edge.getAttribute('data-source')}>${edge.getAttribute('data-target')}`)).toEqual(['0101101>0101102', '0101102>0101201', '0101102>0101401']);
  expect(screen.getAllByTestId('cross-view-edge')).toHaveLength(2);
  expect(document.body.textContent).not.toMatch(/Relationship Group|Connected Group|Curriculum Atlas|Curriculum Workbench/i);
});

it('focuses a course, its direct prerequisites and dependents without moving the graph', async () => {
  mount();
  const initialPositions = screen.getAllByTestId(/^flow-node-/).map((node) => [node.getAttribute('data-course-id'), node.getAttribute('data-x'), node.getAttribute('data-y')]);
  fireEvent.click(screen.getByRole('button', { name: '0101102' }));
  expect(flowMock.setCenter).not.toHaveBeenCalled();
  for (const id of ['0101101', '0101102', '0101201', '0101401']) expect(screen.getByTestId(`flow-node-${id}`).getAttribute('data-dimmed')).toBe('false');
  expect(screen.getByTestId('flow-node-0120001').getAttribute('data-dimmed')).toBe('true');
  const focusedEdges = screen.getAllByTestId('flow-edge').filter((edge) => edge.getAttribute('data-edge-class')?.includes('edgeFocused'));
  expect(focusedEdges.map((edge) => `${edge.getAttribute('data-source')}>${edge.getAttribute('data-target')}`).sort()).toEqual(['0101101>0101102', '0101102>0101201', '0101102>0101401']);
  expect(new Set(focusedEdges.map((edge) => edge.getAttribute('data-edge-class')).filter(Boolean)).size).toBe(1);
  expect(screen.getAllByTestId(/^flow-node-/).map((node) => [node.getAttribute('data-course-id'), node.getAttribute('data-x'), node.getAttribute('data-y')])).toEqual(initialPositions);
  fireEvent.click(screen.getByRole('button', { name: 'Close' }));
  expect(screen.getByTestId('flow-node-0120001').getAttribute('data-dimmed')).toBe('false');
});

it('supports temporary pointer and keyboard relationship focus without overriding a selected course', () => {
  mount();
  fireEvent.mouseEnter(screen.getByTestId('flow-node-0101102'));
  expect(screen.getByTestId('flow-node-0101101').getAttribute('data-highlighted')).toBe('true');
  expect(screen.getByTestId('flow-node-0120001').getAttribute('data-highlighted')).toBe('false');
  expect(screen.getAllByTestId(/^flow-node-/).every((node) => node.getAttribute('data-dimmed') === 'false')).toBe(true);
  expect(screen.getAllByTestId('flow-edge').some((edge) => edge.getAttribute('data-edge-class')?.includes('edgeFocused'))).toBe(true);
  expect(screen.getAllByTestId('flow-edge').some((edge) => edge.getAttribute('data-edge-class')?.includes('edgeDimmed'))).toBe(false);
  fireEvent.mouseLeave(screen.getByTestId('flow-node-0101102'));
  expect(screen.getByTestId('flow-node-0101101').getAttribute('data-highlighted')).toBe('false');
  fireEvent.focus(screen.getByRole('button', { name: '0101102' }));
  expect(screen.getByTestId('flow-node-0120001').getAttribute('data-dimmed')).toBe('true');
  expect(screen.getByTestId('flow-node-0101401').getAttribute('data-dimmed')).toBe('false');
  fireEvent.click(screen.getByRole('button', { name: '0101102' }));
  fireEvent.mouseEnter(screen.getByTestId('flow-node-0120001'));
  expect(screen.getByTestId('flow-node-0101101').getAttribute('data-dimmed')).toBe('false');
  expect(screen.getByTestId('flow-node-0101102').getAttribute('data-dimmed')).toBe('false');
});

it('filters by multiple academic categories, preserves prerequisite context, and keeps layout positions', () => {
  mount();
  const before = screen.getAllByTestId(/^flow-node-/).map((node) => [node.getAttribute('data-course-id'), node.getAttribute('data-x'), node.getAttribute('data-y')]);
  fireEvent.click(screen.getByRole('button', { name: /Major required/ }));
  expect(screen.getByTestId('flow-node-0101201').getAttribute('data-dimmed')).toBe('false');
  expect(screen.getByTestId('flow-node-0101102').getAttribute('data-dimmed')).toBe('false');
  expect(screen.getByTestId('flow-node-0101101').getAttribute('data-dimmed')).toBe('true');
  expect(screen.getAllByTestId(/^flow-node-/).map((node) => [node.getAttribute('data-course-id'), node.getAttribute('data-x'), node.getAttribute('data-y')])).toEqual(before);
  fireEvent.click(screen.getByRole('button', { name: /Major elective/ }));
  expect(screen.getByRole('button', { name: /Major elective/ }).getAttribute('aria-pressed')).toBe('true');
  fireEvent.click(screen.getByRole('button', { name: 'Show all courses' }));
  expect(screen.getByTestId('flow-node-0101101').getAttribute('data-dimmed')).toBe('false');
});

it('keeps university courses in their own two sections and preserves cross-view prerequisites', () => {
  mount();
  fireEvent.click(screen.getByRole('button', { name: /University Courses/ }));
  expect(screen.getByRole('heading', { name: 'Required university courses' })).toBeTruthy();
  expect(screen.getByRole('heading', { name: 'Elective university courses' })).toBeTruthy();
  const universityView = screen.getByRole('region', { name: 'University Courses' });
  expect(universityView.querySelector('[data-course-id="0101401"]')).toBeNull();
  expect(within(universityView).getByRole('button', { name: /0120001 prerequisite for 0420172/ })).toBeTruthy();
  fireEvent.click(within(universityView).getByRole('button', { name: /0120001 prerequisite for 0420172/ }));
  expect(screen.getByRole('button', { name: /Study Plan/ }).getAttribute('aria-pressed')).toBe('true');
  expect(screen.getByRole('heading', { name: 'حاسوب استدراكي' })).toBeTruthy();
});

it('searches the entire catalog and switches to the result course view', () => {
  mount();
  fireEvent.change(screen.getByLabelText('Search all courses'), { target: { value: '0420172' } });
  fireEvent.click(screen.getByRole('button', { name: /^0420172/ }));
  expect(screen.getByRole('button', { name: /University Courses/ }).getAttribute('aria-pressed')).toBe('true');
  expect((screen.getByLabelText('Search all courses') as HTMLInputElement).value).toBe('');
  expect(screen.getByRole('heading', { name: 'ثقافة رقمية' })).toBeTruthy();
  fireEvent.change(screen.getByLabelText('Search all courses'), { target: { value: '0101102' } });
  fireEvent.click(screen.getByRole('button', { name: '0101102 Programming' }));
  expect(flowMock.setCenter).toHaveBeenCalled();
});

it('uses the existing shared completed and desired actions and their separate exemption state', () => {
  state.selection = { completed: ['0101102'], desired: [] };
  state.academicRecord = { status: 'unknown', context: { exempted_course_ids: ['0101201'] } };
  mount();
  expect((screen.getByRole('checkbox', { name: /Completed: 0101102/ }) as HTMLInputElement).checked).toBe(true);
  expect(screen.getByRole('button', { name: /Desired: 0101102/ }).getAttribute('aria-pressed')).toBe('false');
  fireEvent.click(screen.getByRole('checkbox', { name: /Completed: 0101201/ }));
  fireEvent.click(screen.getByRole('button', { name: /Desired: 0101201/ }));
  expect(state.addCompletedCourse).toHaveBeenCalledWith('0101201');
  expect(state.toggleDesired).toHaveBeenCalledWith('0101201');
  fireEvent.click(screen.getByRole('button', { name: '0101201' }));
  expect(screen.getByText('◈ Exemption recorded')).toBeTruthy();
  expect(screen.getByRole('link', { name: /Open S09 course details/ }).getAttribute('href')).toBe('/workspace/course/0101201');
});

it('reports the prerequisite completion state, review status, and S09 details in the context panel', () => {
  state.selection = { completed: ['0101102'], desired: [] };
  mount();
  fireEvent.click(screen.getByRole('button', { name: '0101201' }));
  expect(screen.getByRole('heading', { name: 'Specialization' })).toBeTruthy();
  const details = screen.getByRole('complementary', { name: 'Selected course details' });
  expect(within(details).getByRole('button', { name: /0101102/ })).toBeTruthy();
  expect(screen.getByText('Completed', { selector: 'em' })).toBeTruthy();
  expect(screen.getByText('Not completed')).toBeTruthy();
  expect(screen.getByText('Not desired')).toBeTruthy();
  expect(screen.getByText('No exemption recorded')).toBeTruthy();
  expect(screen.getByText(/Prerequisite coverage needs review: incomplete/)).toBeTruthy();
  expect(screen.getByRole('link', { name: /Open S09 course details/ })).toBeTruthy();
});

it('labels complete prerequisite coverage without a review warning', () => {
  mount();
  fireEvent.click(screen.getByRole('button', { name: '0101101' }));
  const details = screen.getByRole('complementary', { name: 'Selected course details' });
  expect(details.textContent).toContain('Prerequisite coverage: complete');
  expect(details.textContent).not.toContain('Prerequisite coverage needs review');
});

it('does not describe incomplete prerequisite coverage as an empty prerequisite list', () => {
  const incomplete = { ...fixture.courses[6], course_id: '0120002', name_ar: 'جامعة غير مكتملة', category: 'university_required', prerequisite_coverage_complete: false, prerequisite_ids: [] };
  mount({ ...fixture, catalog_count: 9, courses: [...fixture.courses, incomplete] });
  fireEvent.click(screen.getByRole('button', { name: /University Courses/ }));
  const course = document.querySelector('[data-course-id="0120002"]');
  expect(course?.textContent).toContain('Coverage incomplete');
  expect(course?.textContent).not.toContain('No prereq. recorded');
});

it('keeps Arabic RTL course names and seven-digit identifiers accessible', () => {
  state.locale = 'ar';
  mount();
  expect(screen.getByRole('button', { name: /الخطة الشجرية/ })).toBeTruthy();
  fireEvent.click(screen.getByRole('button', { name: /المواد الحرة/ }));
  expect(screen.getByRole('region', { name: 'المواد الحرة' }).querySelector('[dir="rtl"]')).toBeTruthy();
  expect(courseName(fixture.courses[0], 'ar')).toBe('مقدمة');
  expect(courseName(fixture.courses[0], 'en')).toBe('Introduction');
  expect(courseName(fixture.courses[4], 'en')).toBe('حاسوب استدراكي');
});

it('keeps unknown categories visible without assigning them to either academic view', () => {
  const unknown = { ...fixture.courses[0], course_id: '0999999', category: 'new_category' };
  const catalog = { ...fixture, catalog_count: 9, courses: [...fixture.courses, unknown] };
  const { container } = mount(catalog);
  expect(screen.getByRole('region', { name: 'Unmapped catalog categories' })).toBeTruthy();
  expect(container.querySelector('[data-course-id="0999999"]')).toBeTruthy();
  expect(screen.getByRole('button', { name: /Study Plan/ }).textContent).toContain('6');
  expect(screen.getByRole('button', { name: /University Courses/ }).textContent).toContain('2');
});

it('keeps the incomplete catalog state and retry action available', () => {
  state.catalogLoading = true;
  const loading = render(<MemoryRouter><CourseTreePage /></MemoryRouter>);
  expect(screen.getByText('Loading course tree…')).toBeTruthy();
  loading.unmount();
  state.catalogLoading = false;
  state.catalogError = 'Catalog unavailable';
  render(<MemoryRouter><CourseTreePage /></MemoryRouter>);
  fireEvent.click(screen.getByRole('button', { name: 'Retry' }));
  expect(state.reloadCatalog).toHaveBeenCalledOnce();
  expect(prerequisiteCoverageLabel('en')).toBe('Prerequisite coverage needs review');
  expect(prerequisiteCoverageLabel('ar')).toBe('تغطية المتطلبات تحتاج مراجعة');
});

it('resets view, search, focus, filters, and the viewport', async () => {
  state.selection = { completed: ['0101102'], desired: ['0101401'] };
  mount();
  fireEvent.click(screen.getByRole('button', { name: /Major required/ }));
  fireEvent.click(screen.getByRole('button', { name: '0101102' }));
  fireEvent.change(screen.getByLabelText('Search all courses'), { target: { value: '0420172' } });
  fireEvent.click(screen.getByRole('button', { name: 'Reset' }));
  await waitFor(() => expect(flowMock.fitView).toHaveBeenCalled());
  expect(screen.getByRole('button', { name: /Study Plan/ }).getAttribute('aria-pressed')).toBe('true');
  expect(screen.queryByRole('heading', { name: 'Specialization' })).toBeNull();
  expect((screen.getByLabelText('Search all courses') as HTMLInputElement).value).toBe('');
  expect(screen.queryByRole('button', { name: 'Show all courses' })).toBeNull();
  expect(state.selection).toEqual({ completed: ['0101102'], desired: ['0101401'] });
});

it('renders the actual 45/16 catalog exactly once across one graph and two university sections', () => {
  const actual = readActualPlan();
  const partition = partitionCourses(actual);
  const catalog: CatalogResponse = { ...fixture, catalog_count: actual.length, courses: actual };
  const { container } = mount(catalog);
  const renderedTreeIds = [...container.querySelectorAll('[data-testid^="flow-node-"]')].map((node) => node.getAttribute('data-course-id')).sort();
  expect(renderedTreeIds).toEqual(partition.studyPlan.map((course) => course.course_id).sort());
  expect(screen.getByTestId('react-flow').getAttribute('data-edge-count')).toBe('34');
  expect(screen.getAllByTestId('cross-view-edge')).toHaveLength(3);
  fireEvent.click(screen.getByRole('button', { name: /University Courses/ }));
  expect(screen.getByRole('heading', { name: 'Required university courses' })).toBeTruthy();
  expect(screen.getByRole('heading', { name: 'Elective university courses' })).toBeTruthy();
  const universityRegion = screen.getByRole('region', { name: 'University Courses' });
  const renderedUniversityIds = [...universityRegion.querySelectorAll('[data-course-id]')].map((node) => node.getAttribute('data-course-id')).sort();
  const uniqueUniversityIds = [...new Set(renderedUniversityIds)];
  expect(uniqueUniversityIds).toEqual(partition.universityCourses.map((course) => course.course_id).sort());
});

it('retains search filtering, relationship direction, and category-specific selection states', () => {
  expect(filterCourses(fixture.courses, 'intro', 'all').map((course) => course.course_id)).toEqual(['0101101']);
  expect(filterCourses(fixture.courses, 'حاسوب', 'all').map((course) => course.course_id)).toEqual(['0120001']);
  expect(filterCourses(fixture.courses, '', 'major_elective').map((course) => course.course_id)).toEqual(['0101401']);
  expect(getCourseConnections('0101102', fixture.courses)).toEqual({ prerequisites: ['0101101'], dependents: ['0101201', '0101401'] });
});

it('switches to category-grouped list mode and filters by the shared student states', () => {
  state.selection = { completed: ['0101102'], desired: [] };
  state.academicRecord = { status: 'unknown', context: { exempted_course_ids: ['0101201'] } };
  mount();
  fireEvent.click(screen.getByRole('button', { name: 'List' }));
  expect(screen.getByRole('button', { name: 'List' }).getAttribute('aria-pressed')).toBe('true');
  expect(screen.getByRole('heading', { name: 'College requirements' })).toBeTruthy();
  fireEvent.click(screen.getByText('Categories and student states'));
  const filters = screen.getByText('Categories and student states').closest('details') as HTMLElement;
  fireEvent.click(within(filters).getByRole('button', { name: /^Completed$/ }));
  const list = document.querySelector('[class*="listCanvas"]');
  expect(list?.querySelector('[data-course-id="0101102"]')).toBeTruthy();
  expect(list?.querySelector('[data-course-id="0101101"]')).toBeNull();
});

it('undoes one course state change only while the shared selection revision is current', () => {
  state.addCompletedCourse.mockImplementation((courseId: string) => {
    state.selection = { completed: [...state.selection.completed, courseId], desired: state.selection.desired.filter((id) => id !== courseId) };
    state.selectionRevision += 1;
  });
  state.removeCompletedCourse.mockImplementation((courseId: string) => {
    state.selection = { ...state.selection, completed: state.selection.completed.filter((id) => id !== courseId) };
    state.selectionRevision += 1;
  });
  mount();
  fireEvent.click(screen.getByRole('checkbox', { name: /Completed: 0101101/ }));
  fireEvent.click(screen.getByRole('button', { name: 'Undo' }));
  expect(state.addCompletedCourse).toHaveBeenCalledWith('0101101');
  expect(state.removeCompletedCourse).toHaveBeenCalledWith('0101101');
  expect(state.selection.completed).toEqual([]);
});

it('shows only fresh Core conditions and links the selected course to Advisor', () => {
  state.isAuditResultFresh = true;
  state.auditResult = {
    checks: [{ course_id: '0101201', status: 'needs_review', reason: 'Review required.', missing_prerequisites: ['0101102'], unmet_conditions: [{ code: 'approval', status: 'unknown', reason: 'Approval information has not been provided.' }] }],
    alternatives: [],
    advisory_notice: 'Advisory only.',
    data_source: 'project_reviewed_pilot',
  };
  mount();
  fireEvent.click(screen.getByRole('button', { name: '0101201' }));
  expect(screen.getByText(/Approval information has not been provided/)).toBeTruthy();
  expect(screen.getByRole('link', { name: 'Ask AI Advisor' }).getAttribute('href')).toBe('/workspace/advisor');
  expect(screen.getByRole('link', { name: /Continue to Planner/ }).getAttribute('href')).toBe('/workspace/planner');
});

it('sends only the explicitly selected course in Advisor route state', () => {
  state.catalog = fixture;
  function AdvisorState() {
    const location = useLocation();
    return <output data-testid="advisor-context">{JSON.stringify(location.state)}</output>;
  }
  render(<MemoryRouter initialEntries={['/workspace/tree']}><Routes>
    <Route path="/workspace/tree" element={<CourseTreePage />} />
    <Route path="/workspace/advisor" element={<AdvisorState />} />
  </Routes></MemoryRouter>);
  expect(screen.queryByRole('link', { name: 'Ask AI Advisor' })).toBeNull();
  fireEvent.click(screen.getByRole('button', { name: '0101201' }));
  fireEvent.click(screen.getByRole('link', { name: 'Ask AI Advisor' }));
  expect(screen.getByTestId('advisor-context').textContent).toBe('{"course_context":{"course_id":"0101201"}}');
});
