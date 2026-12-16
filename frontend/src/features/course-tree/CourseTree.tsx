import { useEffect, useMemo, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { Background, Controls, Handle, Position, ReactFlow, type Edge, type Node, type NodeProps, type ReactFlowInstance } from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { useAppState } from '../../app/state/useAppState';
import { Button } from '../../components/ui/Button';
import type { CatalogCourse, CourseCheck, Locale } from '../../lib/contracts';
import { buildCourseEdges, courseName, COURSE_NODE_HEIGHT, COURSE_NODE_WIDTH, courseView, filterCourses, getCourseConnections, layoutCourses, partitionCourses, prerequisiteCoverageLabel } from './courseTreeModel';
import styles from './CourseTree.module.css';

type View = 'study' | 'university';
type DisplayMode = 'tree' | 'list';
type StudentFilter = 'remaining' | 'completed' | 'desired' | 'exempted';
type Relationship = { prerequisite: CatalogCourse; dependent: CatalogCourse };
type UndoSelection = {
  courseId: string;
  completed: boolean;
  desired: boolean;
  afterCompleted: boolean;
  afterDesired: boolean;
  revision: number;
};

const categoryNames: Record<string, [string, string]> = {
  university_required: ['Required university courses', 'المواد الحرة الإجبارية'],
  university_elective: ['Elective university courses', 'المواد الحرة الاختيارية'],
  college_required: ['College requirements', 'متطلبات الكلية'],
  major_required: ['Major required', 'متطلبات التخصص الإجبارية'],
  major_family_required: ['Major family requirements', 'متطلبات عائلة التخصص'],
  supporting_required: ['Supporting requirements', 'المتطلبات المساندة'],
  major_elective: ['Major elective', 'اختياري تخصص'],
  remedial: ['Remedial courses', 'المقررات الاستدراكية'],
};

const categoryStyles: Record<string, string> = {
  university_required: styles.universityRequired,
  university_elective: styles.universityElective,
  college_required: styles.collegeRequired,
  major_required: styles.majorRequired,
  major_family_required: styles.majorFamilyRequired,
  supporting_required: styles.supportingRequired,
  major_elective: styles.majorElective,
  remedial: styles.remedial,
};

const studyCategories = ['college_required', 'major_required', 'major_family_required', 'major_elective', 'supporting_required', 'remedial'];
const categoryName = (category: string, locale: Locale) => categoryNames[category]?.[locale === 'ar' ? 1 : 0] ?? category;
const courseNameLocale = (course: CatalogCourse, locale: Locale): Locale => locale === 'ar' || !course.name_en ? 'ar' : 'en';

type TileProps = {
  course: CatalogCourse;
  locale: Locale;
  selected: boolean;
  completed: boolean;
  desired: boolean;
  exempted: boolean;
  highlighted: boolean;
  dimmed: boolean;
  hasConditions: boolean;
  graphNode?: boolean;
  onSelect: (id: string) => void;
  onHover: (id: string | null) => void;
  onKeyboardFocus: (id: string | null) => void;
  onCompleted: (id: string) => void;
  onDesired: (id: string) => void;
};

function CourseTile({ course, locale, selected, completed, desired, exempted, highlighted, dimmed, hasConditions, graphNode, onSelect, onHover, onKeyboardFocus, onCompleted, onDesired }: TileProps) {
  const selectedOnPointerDown = useRef(false);
  const actionPointer = useRef<{ x: number; y: number; moved: boolean } | null>(null);
  const ar = locale === 'ar';
  const name = courseName(course, locale);
  const nameLocale = courseNameLocale(course, locale);
  const credits = course.credits === null ? (ar ? 'الساعات غير محددة' : 'Credits unavailable') : `${course.credits} ${ar ? 'ساعات' : 'credits'}`;
  const relationshipStatus = course.prerequisite_ids.length
    ? `${course.prerequisite_ids.length} ${ar ? 'متطلب مسجل' : 'prereq.'}`
    : course.prerequisite_coverage_complete
      ? (ar ? 'لا متطلبات مسجلة' : 'No prereq. recorded')
      : (ar ? 'التغطية غير مكتملة' : 'Coverage incomplete');
  const classes = [
    styles.tile,
    categoryStyles[course.category],
    selected && styles.tileSelected,
    highlighted && styles.tileHighlighted,
    dimmed && styles.tileDimmed,
    completed && styles.tileCompleted,
    desired && styles.tileDesired,
  ].filter(Boolean).join(' ');

  // React Flow can move the node before mouseup, so pointer selection cannot rely on click alone.
  return <div className={classes} dir={ar ? 'rtl' : 'ltr'} data-course-id={course.course_id} data-highlighted={highlighted} data-dimmed={dimmed} onMouseEnter={() => onHover(course.course_id)} onMouseLeave={() => onHover(null)} onFocusCapture={() => onKeyboardFocus(course.course_id)} onBlurCapture={(event) => { if (!(event.relatedTarget instanceof HTMLElement) || !event.currentTarget.contains(event.relatedTarget)) onKeyboardFocus(null); }}>
    <button type="button" className={`${styles.tileSelect} nodrag nopan`} aria-pressed={selected}
      onPointerDown={(event) => {
        selectedOnPointerDown.current = Boolean(graphNode && event.pointerType === 'mouse' && event.button === 0);
        if (selectedOnPointerDown.current) onSelect(course.course_id);
      }}
      onClick={(event) => {
        event.stopPropagation();
        if (!selectedOnPointerDown.current || event.detail === 0) onSelect(course.course_id);
        selectedOnPointerDown.current = false;
      }} aria-label={`${course.course_id} ${name}`}>
      <span className={styles.tileId}><bdi dir="ltr">{course.course_id}</bdi></span>
      <span className={styles.tileCategory}>{categoryName(course.category, locale)}</span>
      <strong className={styles.tileName} lang={nameLocale} dir={nameLocale === 'ar' ? 'rtl' : 'ltr'}>{name}</strong>
      <span className={styles.tileFoot}>
        {credits}<span aria-hidden="true">·</span>{relationshipStatus}
        {!course.prerequisite_coverage_complete && <span className={styles.reviewDot} title={prerequisiteCoverageLabel(locale)} aria-label={prerequisiteCoverageLabel(locale)}>!</span>}
        {hasConditions && <span className={styles.conditionFlag} title={ar ? 'شروط إضافية من Core' : 'Additional Core conditions'} aria-label={ar ? 'شروط إضافية من Core' : 'Additional Core conditions'}>C</span>}
        {exempted && <span className={styles.exemption}>{ar ? 'إعفاء' : 'Exempt'}</span>}
      </span>
    </button>
    <div className={`${styles.tileActions} nodrag nopan`}
      onPointerDown={(event) => {
        event.stopPropagation();
        if (!graphNode || !event.isPrimary || event.button !== 0) return;
        actionPointer.current = { x: event.clientX, y: event.clientY, moved: false };
        // Keep the original target through mouseup so labels retain native activation.
        (event.target as Element).setPointerCapture?.(event.pointerId);
      }}
      onPointerMove={(event) => {
        const start = actionPointer.current;
        if (start && Math.hypot(event.clientX - start.x, event.clientY - start.y) > 6) start.moved = true;
      }}
      onPointerUp={(event) => {
        const start = actionPointer.current;
        if (start && Math.hypot(event.clientX - start.x, event.clientY - start.y) > 6) start.moved = true;
      }}
      onPointerCancel={() => { actionPointer.current = null; }}
      onMouseDown={(event) => event.stopPropagation()}
      onTouchStart={(event) => event.stopPropagation()}
      onKeyDown={(event) => event.stopPropagation()}
      onKeyUp={(event) => event.stopPropagation()}
      onClickCapture={(event) => {
        if (event.detail > 0 && actionPointer.current?.moved) {
          event.preventDefault();
          event.stopPropagation();
        }
        actionPointer.current = null;
      }}
      onClick={(event) => event.stopPropagation()}>
      <label data-course-action className={styles.completeControl} title={ar ? 'تحديد كمكتمل' : 'Mark completed'}>
        <input type="checkbox" checked={completed} onChange={() => onCompleted(course.course_id)} aria-label={`${ar ? 'مكتمل' : 'Completed'}: ${course.course_id} ${name}`} />
        <span>{completed ? (ar ? 'مكتمل ✓' : 'Done ✓') : (ar ? 'مكتمل' : 'Done')}</span>
      </label>
      <button data-course-action type="button" className={`${styles.desiredControl} ${desired ? styles.desiredActive : ''}`} aria-pressed={desired} aria-label={`${ar ? 'مرغوب' : 'Desired'}: ${course.course_id} ${name}`} onClick={() => onDesired(course.course_id)}>
        <span aria-hidden="true">{desired ? '★' : '☆'}</span><span>{ar ? 'مرغوب' : 'Desired'}</span>
      </button>
    </div>
  </div>;
}

type CourseNodeData = TileProps;
type CourseNode = Node<CourseNodeData, 'course'>;

const handleSize = 7; // Matches the handle dimensions in CourseTree.module.css.

function CourseGraphNode({ data }: NodeProps<CourseNode>) {
  const sourceSide = data.locale === 'ar' ? Position.Left : Position.Right;
  const targetSide = data.locale === 'ar' ? Position.Right : Position.Left;
  return <div className={styles.graphNode}>
    <Handle type="target" position={targetSide} aria-label="Prerequisite input" />
    <CourseTile {...data} />
    <Handle type="source" position={sourceSide} aria-label="Dependent course output" />
  </div>;
}

const nodeTypes = { course: CourseGraphNode };

export function CourseTreePage() {
  const { locale, selection, selectionRevision, academicRecord, catalog, catalogError, catalogLoading, reloadCatalog, addCompletedCourse, removeCompletedCourse, toggleDesired, auditResult, isAuditResultFresh } = useAppState();
  const ar = locale === 'ar';
  const [view, setView] = useState<View>('study');
  const [displayMode, setDisplayMode] = useState<DisplayMode>('tree');
  const [query, setQuery] = useState('');
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [hoveredId, setHoveredId] = useState<string | null>(null);
  const [keyboardFocusedId, setKeyboardFocusedId] = useState<string | null>(null);
  const [categoryFilters, setCategoryFilters] = useState<string[]>([]);
  const [studentFilters, setStudentFilters] = useState<StudentFilter[]>([]);
  const [filtersOpen, setFiltersOpen] = useState(false);
  const [progressOpen, setProgressOpen] = useState(false);
  const [undo, setUndo] = useState<UndoSelection | null>(null);
  const [undoMessage, setUndoMessage] = useState<string | null>(null);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [resetVersion, setResetVersion] = useState(0);
  const viewAreaRef = useRef<HTMLElement | null>(null);
  const graphFlow = useRef<ReactFlowInstance<CourseNode, Edge> | null>(null);
  const paneAction = useRef<{ x: number; y: number; moved: boolean } | null>(null);
  const centerSelection = useRef(true);
  const courses = useMemo(() => catalog?.courses ?? [], [catalog]);
  const byId = useMemo(() => new Map(courses.map((course) => [course.course_id, course])), [courses]);
  const partition = useMemo(() => partitionCourses(courses), [courses]);
  const selectedCourse = selectedId ? byId.get(selectedId) ?? null : null;
  const activeFocusId = selectedId ?? keyboardFocusedId;
  const focusedId = activeFocusId ?? hoveredId;
  const searchResults = useMemo(() => filterCourses(courses, query, 'all'), [courses, query]);
  const connections = useMemo(() => selectedId ? getCourseConnections(selectedId, courses) : { prerequisites: [], dependents: [] }, [selectedId, courses]);
  const focusConnections = useMemo(() => focusedId ? getCourseConnections(focusedId, courses) : { prerequisites: [], dependents: [] }, [focusedId, courses]);
  const relatedIds = useMemo(() => new Set(focusedId ? [focusedId, ...focusConnections.prerequisites, ...focusConnections.dependents] : []), [focusedId, focusConnections]);
  const coreChecks = useMemo(() => new Map((isAuditResultFresh ? auditResult?.checks ?? [] : []).map((check) => [check.course_id, check])), [isAuditResultFresh, auditResult]);
  const positions = useMemo(() => layoutCourses(partition.studyPlan, locale), [partition.studyPlan, locale]);
  const positionById = useMemo(() => new Map(positions.map(({ id, position }) => [id, position])), [positions]);
  const graphWidth = Math.max(560, ...positions.map(({ position }) => position.x + COURSE_NODE_WIDTH + 24));
  const graphHeight = Math.max(560, ...positions.map(({ position }) => position.y + COURSE_NODE_HEIGHT + 24));
  const exemptedIds = useMemo(() => new Set(academicRecord.context.exempted_course_ids ?? []), [academicRecord.context.exempted_course_ids]);
  const completedIds = useMemo(() => new Set(selection.completed), [selection.completed]);
  const desiredIds = useMemo(() => new Set(selection.desired), [selection.desired]);
  const universityCount = partition.universityCourses.length;
  const recordedRelationshipCount = courses.reduce((sum, course) => sum + course.prerequisite_ids.length, 0);
  const currentViewCourses = view === 'study' ? partition.studyPlan : partition.universityCourses;

  const matchesStudentFilter = (course: CatalogCourse) => studentFilters.length === 0 || studentFilters.some((filter) => {
    if (filter === 'completed') return completedIds.has(course.course_id);
    if (filter === 'desired') return desiredIds.has(course.course_id);
    if (filter === 'exempted') return exemptedIds.has(course.course_id);
    return !completedIds.has(course.course_id) && !exemptedIds.has(course.course_id);
  });
  const matchesListFilters = (course: CatalogCourse) => (categoryFilters.length === 0 || categoryFilters.includes(course.category)) && matchesStudentFilter(course);
  const hasFilters = categoryFilters.length > 0 || studentFilters.length > 0;
  const filterMatches = useMemo(() => currentViewCourses.filter((course) => {
    const categoryMatch = categoryFilters.length === 0 || categoryFilters.includes(course.category);
    const stateMatch = studentFilters.length === 0 || studentFilters.some((filter) => {
      if (filter === 'completed') return completedIds.has(course.course_id);
      if (filter === 'desired') return desiredIds.has(course.course_id);
      if (filter === 'exempted') return exemptedIds.has(course.course_id);
      return !completedIds.has(course.course_id) && !exemptedIds.has(course.course_id);
    });
    return categoryMatch && stateMatch;
  }), [currentViewCourses, categoryFilters, studentFilters, completedIds, desiredIds, exemptedIds]);
  const filterContextIds = useMemo(() => hasFilters
    ? new Set(filterMatches.flatMap((course) => [course.course_id, ...getCourseConnections(course.course_id, partition.studyPlan).prerequisites, ...getCourseConnections(course.course_id, partition.studyPlan).dependents]))
    : new Set<string>(), [hasFilters, filterMatches, partition.studyPlan]);

  useEffect(() => {
    const syncFullscreen = () => setIsFullscreen(!!viewAreaRef.current && document.fullscreenElement === viewAreaRef.current);
    document.addEventListener('fullscreenchange', syncFullscreen);
    return () => document.removeEventListener('fullscreenchange', syncFullscreen);
  }, []);

  const onSelect = (id: string, center = true) => {
    const course = byId.get(id);
    if (!course) return;
    centerSelection.current = center;
    const targetView = courseView(course.category);
    if (targetView) {
      if (targetView !== view) setCategoryFilters([]);
      setView(targetView);
    }
    setQuery('');
    setSelectedId(id);
  };

  useEffect(() => {
    if (!centerSelection.current || view !== 'study' || !selectedId || query.trim()) return;
    const position = positionById.get(selectedId);
    if (position) graphFlow.current?.setCenter(position.x + COURSE_NODE_WIDTH / 2, position.y + COURSE_NODE_HEIGHT / 2, { zoom: 0.95, duration: 180 });
  }, [view, selectedId, query, positionById]);

  useEffect(() => {
    if (view !== 'study' || query.trim() || selectedId || categoryFilters.length) return;
    requestAnimationFrame(() => graphFlow.current?.fitView({ padding: 0.025, duration: 160, maxZoom: 1 }));
  }, [view, query, selectedId, categoryFilters, resetVersion]);

  const rememberSelection = (id: string, afterCompleted: boolean, afterDesired: boolean) => {
    setUndo({ courseId: id, completed: completedIds.has(id), desired: desiredIds.has(id), afterCompleted, afterDesired, revision: selectionRevision + 1 });
    setUndoMessage(null);
  };
  const onCompleted = (id: string) => {
    const nextCompleted = !completedIds.has(id);
    rememberSelection(id, nextCompleted, nextCompleted ? false : desiredIds.has(id));
    if (nextCompleted) addCompletedCourse(id);
    else removeCompletedCourse(id);
  };
  const onDesired = (id: string) => {
    const nextDesired = !desiredIds.has(id);
    rememberSelection(id, nextDesired ? false : completedIds.has(id), nextDesired);
    toggleDesired(id);
  };
  const restoreSelection = () => {
    if (!undo) return;
    if (selectionRevision !== undo.revision || completedIds.has(undo.courseId) !== undo.afterCompleted || desiredIds.has(undo.courseId) !== undo.afterDesired) {
      setUndo(null);
      setUndoMessage(ar ? 'لم يُنفذ التراجع لأن حالة المقرر تغيّرت.' : 'Undo skipped because this course selection changed.');
      return;
    }
    if (undo.completed) addCompletedCourse(undo.courseId);
    else if (undo.desired) {
      if (completedIds.has(undo.courseId)) removeCompletedCourse(undo.courseId);
      if (!desiredIds.has(undo.courseId)) toggleDesired(undo.courseId);
    } else {
      if (completedIds.has(undo.courseId)) removeCompletedCourse(undo.courseId);
      if (desiredIds.has(undo.courseId)) toggleDesired(undo.courseId);
    }
    setUndo(null);
    setUndoMessage(null);
  };
  const tileProps = (course: CatalogCourse): TileProps => {
    const selected = selectedId === course.course_id;
    const focusGraphActive = view === 'study' && displayMode === 'tree';
    const highlighted = selected || (focusGraphActive && relatedIds.has(course.course_id));
    // Hover highlights relationships without fading the rest of the graph on every pointer move.
    const dimmedByFocus = focusGraphActive && Boolean(activeFocusId && !highlighted);
    const dimmedByFilter = view === 'study' && displayMode === 'tree' && hasFilters && !matchesListFilters(course) && !filterContextIds.has(course.course_id);
    return {
      course,
      locale,
      selected,
      completed: completedIds.has(course.course_id),
      desired: selection.desired.includes(course.course_id),
      exempted: exemptedIds.has(course.course_id),
      highlighted,
      dimmed: dimmedByFocus || dimmedByFilter,
      hasConditions: Boolean(coreChecks.get(course.course_id)?.unmet_conditions?.length),
      onSelect,
      onHover: setHoveredId,
      onKeyboardFocus: (id) => { if (!selectedId) setKeyboardFocusedId(id); },
      onCompleted,
      onDesired,
    };
  };

  const studyEdges = useMemo(() => buildCourseEdges(partition.studyPlan).map((edge) => {
    const focusEdge = Boolean(focusedId && (edge.source === focusedId || edge.target === focusedId));
    const filterEdge = hasFilters && !filterContextIds.has(edge.source) && !filterContextIds.has(edge.target);
    return { ...edge, className: focusEdge ? styles.edgeFocused : activeFocusId || filterEdge ? styles.edgeDimmed : styles.edge };
  }), [partition.studyPlan, focusedId, activeFocusId, hasFilters, filterContextIds]);

  const sourcePosition = ar ? Position.Left : Position.Right;
  const targetPosition = ar ? Position.Right : Position.Left;
  // The tiles are fixed-size. Supply their geometry so controlled updates can draw before ResizeObserver runs.
  const measured = { width: COURSE_NODE_WIDTH, height: COURSE_NODE_HEIGHT };
  const handles: CourseNode['handles'] = (['source', 'target'] as const).map((type) => {
    const position = type === 'source' ? sourcePosition : targetPosition;
    return {
      type,
      position,
      x: (position === Position.Left ? 0 : measured.width) - handleSize / 2,
      y: (measured.height - handleSize) / 2,
      width: handleSize,
      height: handleSize,
    };
  });
  const studyNodes: CourseNode[] = positions.map(({ id, position }) => ({
    id,
    type: 'course',
    position,
    data: { ...tileProps(byId.get(id) as CatalogCourse), graphNode: true, onSelect: (courseId) => onSelect(courseId, false) },
    measured,
    handles,
    sourcePosition,
    targetPosition,
  }));

  const crossViewRelationships = useMemo<Relationship[]>(() => courses.flatMap((dependent) => dependent.prerequisite_ids.flatMap((prerequisiteId) => {
    const prerequisite = byId.get(prerequisiteId);
    const sourceView = prerequisite ? courseView(prerequisite.category) : null;
    const targetView = courseView(dependent.category);
    return prerequisite && sourceView && targetView && sourceView !== targetView ? [{ prerequisite, dependent }] : [];
  })), [courses, byId]);

  const universityPrerequisites = (course: CatalogCourse) => course.prerequisite_ids
    .map((id) => byId.get(id))
    .filter((item): item is CatalogCourse => item !== undefined && courseView(item.category) === 'study');

  const reset = () => {
    setView('study');
    setDisplayMode('tree');
    setQuery('');
    setSelectedId(null);
    setHoveredId(null);
    setCategoryFilters([]);
    setStudentFilters([]);
    setResetVersion((value) => value + 1);
  };

  const toggleStudentFilter = (filter: StudentFilter) => setStudentFilters((current) => current.includes(filter) ? current.filter((item) => item !== filter) : [...current, filter]);
  const toggleFullscreen = async () => {
    if (document.fullscreenElement) await document.exitFullscreen?.();
    else await viewAreaRef.current?.requestFullscreen?.();
  };

  const toggleCategory = (category: string) => setCategoryFilters((current) => current.includes(category)
    ? current.filter((item) => item !== category)
    : [...current, category]);

  if (catalogLoading) return <StatePage locale={locale} title={ar ? 'جارٍ تحميل شجرة المقررات…' : 'Loading course tree…'} />;
  if (catalogError) return <StatePage locale={locale} title={ar ? 'تعذر تحميل شجرة المقررات' : 'Could not load course tree'} message={catalogError} onRetry={() => void reloadCatalog()} />;
  if (!catalog || courses.length === 0) return <StatePage locale={locale} title={ar ? 'لا توجد مقررات' : 'No courses available'} />;

  const renderTiles = (items: CatalogCourse[]) => <div className={styles.tileGrid}>{items.map((course) => <CourseTile key={course.course_id} {...tileProps(course)} />)}</div>;
  const renderGroupedList = (items: CatalogCourse[], respectFilters = true) => {
    const categoryOrder = [...studyCategories, 'university_required', 'university_elective'];
    const categories = categoryOrder.filter((category) => items.some((course) => course.category === category));
    return categories.map((category) => {
      const group = items.filter((course) => course.category === category && (!respectFilters || matchesListFilters(course)));
      if (group.length === 0) return null;
      return <section className={styles.listGroup} key={category} aria-label={categoryName(category, locale)}>
        <div className={styles.sectionHead}><h2>{categoryName(category, locale)}</h2><span>{group.length}</span></div>
        <div className={styles.listGrid}>{group.map((course) => <CourseTile key={course.course_id} {...tileProps(course)} />)}</div>
      </section>;
    });
  };
  const renderUniversityCourses = (items: CatalogCourse[]) => <div className={styles.universityGrid}>{items.map((course) => <div className={styles.universityItem} key={course.course_id}>
    <CourseTile {...tileProps(course)} />
    {universityPrerequisites(course).map((prerequisite) => <button className={styles.crossViewPrerequisite} key={prerequisite.course_id} type="button" onClick={() => onSelect(prerequisite.course_id)} aria-label={`${prerequisite.course_id} prerequisite for ${course.course_id}`}>
      <span className={styles.crossViewLabel}>{ar ? 'متطلب في الخطة الشجرية' : 'Prerequisite in Study Plan'}</span><bdi dir="ltr">{prerequisite.course_id}</bdi><span lang={courseNameLocale(prerequisite, locale)} dir={courseNameLocale(prerequisite, locale) === 'ar' ? 'rtl' : 'ltr'}>{courseName(prerequisite, locale)}</span>
    </button>)}
  </div>)}</div>;
  const completedCount = selection.completed.length;
  const desiredCount = selection.desired.length;
  const exemptedCount = exemptedIds.size;
  const categoryFilterChoices = [...new Set(currentViewCourses.map((course) => course.category))];
  const undoFresh = Boolean(undo && selectionRevision === undo.revision);
  const selectedDetails = selectedCourse && <CourseDetails course={selectedCourse} locale={locale} completed={completedIds.has(selectedCourse.course_id)} desired={desiredIds.has(selectedCourse.course_id)} exempted={exemptedIds.has(selectedCourse.course_id)} completedIds={completedIds} exemptedIds={exemptedIds} prerequisites={connections.prerequisites} dependents={connections.dependents} byId={byId} coreCheck={coreChecks.get(selectedCourse.course_id)} onSelect={onSelect} onClose={() => setSelectedId(null)} onCompleted={() => onCompleted(selectedCourse.course_id)} onDesired={() => onDesired(selectedCourse.course_id)} />;

  return <article className={styles.page}>
    <header className={styles.header}>
      <h1>{ar ? 'شجرة المقررات' : 'Course tree'}</h1>
      <span className={styles.headerFacts}>{courses.length} {ar ? 'مقررًا' : 'courses'} · {recordedRelationshipCount} {ar ? 'علاقة مسجلة' : 'recorded relationships'}</span>
    </header>

    <section className={styles.progressSummary} aria-label={ar ? 'ملخص اختيارات الطالب' : 'Student selection summary'}>
      <div className={styles.progressTop}>
        <span>{ar ? `مكتمل ${completedCount} · مرغوب ${desiredCount} · معفى ${exemptedCount}` : `${completedCount} completed · ${desiredCount} desired · ${exemptedCount} exempted`}</span>
        <button type="button" aria-expanded={progressOpen} onClick={() => setProgressOpen((open) => !open)}>{progressOpen ? (ar ? 'إخفاء التفاصيل' : 'Hide details') : (ar ? 'تفاصيل الاختيارات' : 'Selection details')}</button>
      </div>
      {progressOpen && <div className={styles.progressDetails}>
        {categoryFilterChoices.map((category) => <span key={category}>{categoryName(category, locale)} · {currentViewCourses.filter((course) => course.category === category && completedIds.has(course.course_id)).length} {ar ? 'مكتمل' : 'completed'} · {currentViewCourses.filter((course) => course.category === category && desiredIds.has(course.course_id)).length} {ar ? 'مرغوب' : 'desired'} · {currentViewCourses.filter((course) => course.category === category && exemptedIds.has(course.course_id)).length} {ar ? 'معفى' : 'exempted'}</span>)}
        <p>{ar ? 'لا يتوفر عقد موثوق لاحتساب الساعات المحتسبة للتخرج أو تقدم المواد الاختيارية؛ هذه أعداد اختياراتك فقط وليست تقدمًا أكاديميًا أو أهلية.' : 'The browser API does not provide Core-counted graduation credits or elective progress. These are selection counts only, not academic progress or eligibility.'}</p>
      </div>}
    </section>

    {(undo || undoMessage) && <div className={styles.undoNotice} role="status" aria-live="polite">
      <span>{undoFresh && undo ? (ar ? `تغيّر اختيار المقرر ${undo.courseId}.` : `Updated course ${undo.courseId}.`) : undoMessage ?? (ar ? 'انتهى التراجع لأن اختيارات أحدث تغيّرت.' : 'Undo expired because newer course selections changed.')}</span>
      {undoFresh && <button type="button" onClick={restoreSelection}>{ar ? 'تراجع' : 'Undo'}</button>}
    </div>}

    <div className={styles.viewSwitch} role="group" aria-label={ar ? 'عرض المقررات' : 'Course view'}>
      <button type="button" aria-pressed={view === 'study'} onClick={() => { setView('study'); setSelectedId(null); setCategoryFilters([]); }}>
        <span>{ar ? 'الخطة الشجرية' : 'Study Plan'}</span><b>{partition.studyPlan.length}</b>
      </button>
      <button type="button" aria-pressed={view === 'university'} onClick={() => { setView('university'); setSelectedId(null); setCategoryFilters([]); }}>
        <span>{ar ? 'المواد الحرة' : 'University Courses'}</span><b>{universityCount}</b>
      </button>
    </div>

    <div className={styles.toolbar}>
      <label className={styles.search}>
        <span>{ar ? 'بحث في جميع المقررات' : 'Search all courses'}</span>
        <input value={query} onChange={(event) => setQuery(event.target.value)} onKeyDown={(event) => { if (event.key === 'Enter' && searchResults[0]) { event.preventDefault(); onSelect(searchResults[0].course_id); } }} dir="auto" aria-label={ar ? 'بحث في جميع المقررات' : 'Search all courses'} placeholder={ar ? 'اسم المادة أو رقمها' : 'Course name or ID'} />
      </label>
      <div className={styles.modeSwitch} role="group" aria-label={ar ? 'طريقة العرض' : 'Display mode'}>
        <button type="button" aria-pressed={displayMode === 'tree'} onClick={() => setDisplayMode('tree')}>{ar ? 'شجرة' : 'Tree'}</button>
        <button type="button" aria-pressed={displayMode === 'list'} onClick={() => setDisplayMode('list')}>{ar ? 'قائمة' : 'List'}</button>
      </div>
      <Link className={styles.plannerLink} to="/workspace/planner">{ar ? 'المتابعة إلى المخطط ←' : 'Continue to Planner →'}</Link>
      <Button variant="quiet" onClick={reset}>{ar ? 'إعادة الضبط' : 'Reset'}</Button>
    </div>

    <details className={styles.filters} open={filtersOpen} onToggle={(event) => setFiltersOpen(event.currentTarget.open)}>
      <summary>{ar ? 'الفئات وحالات الاختيار' : 'Categories and student states'}{hasFilters && <b>{filterMatches.length}</b>}</summary>
      <div className={styles.filterSection} role="group" aria-label={ar ? 'تصفية حسب الفئة الأكاديمية' : 'Filter by academic category'}>
        <span>{ar ? 'الفئات الأكاديمية' : 'Academic categories'}</span>
        {categoryFilterChoices.map((category) => <button className={styles.filterChip} key={category} type="button" aria-pressed={categoryFilters.includes(category)} onClick={() => toggleCategory(category)}>
          <i className={categoryStyles[category]} aria-hidden="true" />{categoryName(category, locale)}<b>{currentViewCourses.filter((course) => course.category === category).length}</b>
        </button>)}
      </div>
      <div className={styles.filterSection} role="group" aria-label={ar ? 'تصفية حسب حالة الاختيار' : 'Filter by student state'}>
        <span>{ar ? 'حالة اختيار الطالب' : 'Student selection state'}</span>
        {(['remaining', 'completed', 'desired', 'exempted'] as StudentFilter[]).map((filter) => <button className={styles.filterChip} key={filter} type="button" aria-pressed={studentFilters.includes(filter)} onClick={() => toggleStudentFilter(filter)}>
          {filter === 'remaining' ? (ar ? 'غير مكتمل أو معفى' : 'Remaining') : filter === 'completed' ? (ar ? 'مكتمل' : 'Completed') : filter === 'desired' ? (ar ? 'مرغوب' : 'Desired') : (ar ? 'معفى' : 'Exempted')}
        </button>)}
        <small>{ar ? 'تعكس هذه الفلاتر الحالات المسجلة فقط ولا تحدد الأهلية.' : 'Filters reflect recorded states only; they do not determine eligibility.'}</small>
      </div>
      {hasFilters && <button className={styles.clearFilters} type="button" onClick={() => { setCategoryFilters([]); setStudentFilters([]); }}>{ar ? 'إظهار كل المقررات' : 'Show all courses'}</button>}
    </details>

    {partition.unclassified.length > 0 && <section className={styles.unclassified} aria-label={ar ? 'فئات تحتاج مراجعة' : 'Unmapped catalog categories'}>
      <h2>{ar ? 'مقررات تحتاج مراجعة فئتها' : 'Courses with an unmapped category'}</h2>
      <p>{ar ? 'لم نضع هذه المقررات في أي عرض أكاديمي تلقائيًا.' : 'These courses are kept visible without assigning them to either academic view.'}</p>
      {renderTiles(partition.unclassified)}
    </section>}

    {displayMode === 'list' && selectedDetails}

    {query.trim() ? <section className={styles.searchPanel}>
      <div className={styles.sectionHead}><h2>{ar ? 'نتائج البحث' : 'Search results'}</h2><span>{searchResults.length}</span></div>
      {searchResults.length ? displayMode === 'list' ? renderGroupedList(searchResults, false) : renderTiles(searchResults) : <p className={styles.emptyLine}>{ar ? 'لا توجد نتائج مطابقة.' : 'No matching courses.'}</p>}
    </section> : view === 'study' ? <>
      <section ref={viewAreaRef} className={styles.tree} aria-label={ar ? 'شجرة المتطلبات المسجلة' : 'Recorded prerequisite tree'}>
        <div className={styles.treeHeader}>
          <span className={styles.legend}><i aria-hidden="true">{ar ? '←' : '→'}</i>{ar ? 'المتطلب السابق إلى المقرر التابع' : 'Prerequisite to dependent course'}</span>
          <span className={styles.treeCount}>{displayMode === 'tree' ? partition.studyPlan.length : filterMatches.length} {ar ? 'مقررًا' : 'courses'}</span>
          {displayMode === 'tree' && <button type="button" onClick={() => graphFlow.current?.fitView({ padding: 0.025, duration: 180, maxZoom: 1 })}>{ar ? 'ملاءمة الشجرة' : 'Fit tree'}</button>}
          {selectedId && <button type="button" onClick={() => { setSelectedId(null); setHoveredId(null); setKeyboardFocusedId(null); }}>{ar ? 'إنهاء التركيز' : 'Clear focus'}</button>}
          <button type="button" disabled={Boolean(query.trim())} onClick={() => void toggleFullscreen()}>{isFullscreen ? (ar ? 'إنهاء ملء الشاشة' : 'Exit full screen') : (ar ? 'ملء الشاشة' : 'Full screen')}</button>
        </div>
        {displayMode === 'tree' ? <div className={styles.mapCanvas} style={{ aspectRatio: `${graphWidth} / ${graphHeight}` }}
          onPointerDownCapture={(event) => {
            paneAction.current = null;
            if (!event.isPrimary || event.button !== 0 || !(event.target instanceof Element) || !event.target.matches('.react-flow__pane')) return;
            const action = Array.from(event.currentTarget.querySelectorAll<HTMLElement>('[data-course-action]')).find((element) => {
              const rect = element.getBoundingClientRect();
              return event.clientX >= rect.left && event.clientX <= rect.right && event.clientY >= rect.top && event.clientY <= rect.bottom;
            });
            const control = action?.querySelector('input') ?? action;
            if (!control) return;
            // Flow can hit the pane over a visible control. Route this press to the control.
            paneAction.current = { x: event.clientX, y: event.clientY, moved: false };
            control.setPointerCapture(event.pointerId);
            event.stopPropagation();
          }}
          onPointerMoveCapture={(event) => {
            const start = paneAction.current;
            if (start && Math.hypot(event.clientX - start.x, event.clientY - start.y) > 6) start.moved = true;
          }}
          onPointerUpCapture={(event) => {
            const start = paneAction.current;
            if (start && Math.hypot(event.clientX - start.x, event.clientY - start.y) > 6) start.moved = true;
          }}
          onPointerCancelCapture={() => { if (paneAction.current) paneAction.current.moved = true; }}
          onMouseDownCapture={(event) => { if (paneAction.current) event.stopPropagation(); }}
          onTouchStartCapture={(event) => { if (paneAction.current) event.stopPropagation(); }}
          onClickCapture={(event) => {
            if (event.detail > 0 && paneAction.current?.moved) {
              event.preventDefault();
              event.stopPropagation();
            }
            paneAction.current = null;
          }}>
          <ReactFlow<CourseNode, Edge>
            nodes={studyNodes}
            edges={studyEdges}
            nodeTypes={nodeTypes}
            onInit={(instance) => { graphFlow.current = instance; }}
            onNodeClick={(_, node) => onSelect(node.id, false)}
            fitView
            fitViewOptions={{ padding: 0.02, maxZoom: 1 }}
            minZoom={0.5}
            maxZoom={1.25}
            nodesConnectable={false}
            nodesDraggable={false}
            nodesFocusable
            elementsSelectable={false}
            panOnDrag
            zoomOnScroll={false}
            aria-label={ar ? 'الخطة الشجرية مع اتجاه المتطلبات' : 'Study Plan prerequisite map'}
          >
            <Controls showInteractive={false} position={ar ? 'bottom-left' : 'bottom-right'} />
            <Background bgColor="var(--graph-background)" color="var(--graph-dot)" gap={22} size={1} />
          </ReactFlow>
        </div> : <div className={styles.listCanvas}>{renderGroupedList(filterMatches)}{hasFilters && filterMatches.length === 0 && <p className={styles.emptyLine}>{ar ? 'لا توجد مقررات مطابقة لهذه الفلاتر.' : 'No courses match these filters.'}</p>}</div>}
        {crossViewRelationships.length > 0 && <section className={styles.crossViewSection} aria-label={ar ? 'علاقات بين الخطة الشجرية والمواد الحرة' : 'Recorded links across the two views'}>
          <h2>{ar ? 'روابط مسجلة مع المواد الحرة' : 'Recorded links to University Courses'}</h2>
          <div>{crossViewRelationships.map(({ prerequisite, dependent }) => <div className={styles.crossViewRow} data-testid="cross-view-edge" key={`${prerequisite.course_id}-${dependent.course_id}`}>
            <button type="button" onClick={() => onSelect(prerequisite.course_id)}><bdi dir="ltr">{prerequisite.course_id}</bdi><span>{courseName(prerequisite, locale)}</span></button>
            <span className={styles.relationArrow} aria-label={ar ? 'متطلب سابق لـ' : 'is prerequisite for'}>{ar ? '←' : '→'}</span>
            <button type="button" onClick={() => onSelect(dependent.course_id)}><bdi dir="ltr">{dependent.course_id}</bdi><span>{courseName(dependent, locale)}</span></button>
          </div>)}</div>
        </section>}
      </section>
      {displayMode === 'tree' && selectedDetails}
    </> : <section ref={viewAreaRef} className={styles.universityView} aria-label={ar ? 'المواد الحرة' : 'University Courses'}>
      <div className={styles.treeHeader}>
        <span className={styles.legend}>{ar ? 'الفئات الجامعية تبقى منفصلة حسب تصنيف الكتالوج.' : 'University categories remain separate as recorded in the catalog.'}</span>
        <button type="button" disabled={Boolean(query.trim())} onClick={() => void toggleFullscreen()}>{isFullscreen ? (ar ? 'إنهاء ملء الشاشة' : 'Exit full screen') : (ar ? 'ملء الشاشة' : 'Full screen')}</button>
      </div>
      <section className={styles.universitySection}>
        <div className={styles.sectionHead}><h2>{categoryName('university_required', locale)}</h2><span>{partition.universityRequired.filter(matchesListFilters).length} / {partition.universityRequired.length} {ar ? 'مقررات ·' : 'courses ·'} {partition.universityRequired.reduce((sum, course) => sum + (course.credits ?? 0), 0)} {ar ? 'ساعة مطلوبة' : 'required credits'}</span></div>
        {displayMode === 'list' ? <div className={styles.listCanvas}>{renderGroupedList(partition.universityRequired.filter(matchesListFilters))}</div> : renderUniversityCourses(partition.universityRequired.filter(matchesListFilters))}
      </section>
      <section className={styles.universitySection}>
        <div className={styles.sectionHead}><h2>{categoryName('university_elective', locale)}</h2><span>{partition.universityElective.filter(matchesListFilters).length} / {partition.universityElective.length} {ar ? 'مقررات متاحة · متطلب الخطة: 6 ساعات' : 'available courses · degree requirement: 6 credits'}</span></div>
        {displayMode === 'list' ? <div className={styles.listCanvas}>{renderGroupedList(partition.universityElective.filter(matchesListFilters))}</div> : renderUniversityCourses(partition.universityElective.filter(matchesListFilters))}
      </section>
      {displayMode === 'tree' && selectedDetails}
    </section>}

    <p className={styles.footerNote}>{catalog.advisory_notice}</p>
  </article>;
}

function CourseDetails({ course, locale, completed, desired, exempted, completedIds, exemptedIds, prerequisites, dependents, byId, coreCheck, onSelect, onClose, onCompleted, onDesired }: {
  course: CatalogCourse;
  locale: Locale;
  completed: boolean;
  desired: boolean;
  exempted: boolean;
  completedIds: Set<string>;
  exemptedIds: Set<string>;
  prerequisites: string[];
  dependents: string[];
  byId: Map<string, CatalogCourse>;
  coreCheck?: CourseCheck;
  onSelect: (id: string) => void;
  onClose: () => void;
  onCompleted: () => void;
  onDesired: () => void;
}) {
  const ar = locale === 'ar';
  const nameLocale = courseNameLocale(course, locale);
  const notMarkedPrerequisites = prerequisites.filter((id) => !completedIds.has(id) && !exemptedIds.has(id));
  const relationshipList = (title: string, ids: string[]) => <div className={styles.relationGroup}>
    <h3>{title}</h3>
    {ids.length ? ids.map((id) => {
      const related = byId.get(id);
      const relatedView = related ? courseView(related.category) : null;
      const status = completedIds.has(id) ? (ar ? 'مكتمل' : 'Completed') : exemptedIds.has(id) ? (ar ? 'معفى' : 'Exempted') : (ar ? 'غير محدد كمكتمل' : 'Not marked complete');
      return <button type="button" key={id} disabled={!related} onClick={() => onSelect(id)}>
        <bdi dir="ltr">{id}</bdi><span lang={related ? courseNameLocale(related, locale) : locale} dir={related && courseNameLocale(related, locale) === 'ar' ? 'rtl' : 'ltr'}>{related ? courseName(related, locale) : (ar ? 'غير موجود في الفهرس' : 'Not in catalog')}</span>
        {related && <em>{status}</em>}{related && relatedView && courseView(course.category) && relatedView !== courseView(course.category) && <small>{ar ? 'عرض آخر' : 'Other view'}</small>}
      </button>;
    }) : <p>{course.prerequisite_coverage_complete ? (ar ? 'لا توجد علاقات مسجلة.' : 'No relationships recorded.') : (ar ? 'تغطية المتطلبات غير مكتملة؛ لا تتوفر قائمة كاملة.' : 'Prerequisite coverage is incomplete; a complete list is unavailable.')}</p>}
  </div>;

  return <aside className={styles.detailsPanel} aria-label={ar ? 'تفاصيل المقرر المحدد' : 'Selected course details'}>
    <div className={styles.detailTop}><span>{ar ? 'تفاصيل المقرر' : 'COURSE DETAILS'}</span><bdi dir="ltr">{course.course_id}</bdi><button type="button" onClick={onClose}>{ar ? 'إغلاق' : 'Close'}</button></div>
    <h2 lang={nameLocale} dir={nameLocale === 'ar' ? 'rtl' : 'ltr'}>{courseName(course, locale)}</h2>
    <p className={styles.detailCategory}>{categoryName(course.category, locale)} · {course.credits === null ? (ar ? 'الساعات غير محددة' : 'Credits unavailable') : `${course.credits} ${ar ? 'ساعات' : 'credits'}`}</p>
    <div className={styles.detailStates}>
      <span className={completed ? styles.stateCompleted : styles.stateNeutral}>{completed ? (ar ? '✓ مكتمل' : '✓ Completed') : (ar ? 'غير مكتمل' : 'Not completed')}</span>
      <span className={desired ? styles.stateDesired : styles.stateNeutral}>{desired ? (ar ? '★ مرغوب' : '★ Desired') : (ar ? 'غير مرغوب' : 'Not desired')}</span>
      <span className={exempted ? styles.stateExemption : styles.stateNeutral}>{exempted ? (ar ? '◈ إعفاء مسجل' : '◈ Exemption recorded') : (ar ? 'لا يوجد إعفاء مسجل' : 'No exemption recorded')}</span>
    </div>
    <p className={styles.coverage}>{ar ? 'مراجعة الفهرس' : 'Catalog review'}: {course.review_status === 'verified' ? (ar ? 'مراجع' : 'Reviewed') : (ar ? 'يحتاج مراجعة' : 'Needs review')} · {course.prerequisite_coverage_complete ? (ar ? 'تغطية المتطلبات' : 'Prerequisite coverage') : prerequisiteCoverageLabel(locale)}: {course.prerequisite_coverage_complete ? (ar ? 'مكتملة' : 'complete') : (ar ? 'غير مكتملة' : 'incomplete')}</p>
    <div className={styles.detailActions}>
      <Button onClick={onCompleted}>{completed ? (ar ? 'إزالة من المكتمل' : 'Remove completed') : (ar ? 'تحديد كمكتمل' : 'Mark completed')}</Button>
      <Button variant="secondary" onClick={onDesired}>{desired ? (ar ? 'إزالة من المرغوب' : 'Remove desired') : (ar ? 'إضافة إلى المرغوب' : 'Add desired')}</Button>
    </div>
    <section className={styles.missingSummary} aria-label={ar ? 'حالة المتطلبات السابقة المباشرة' : 'Direct prerequisite status'}>
      <strong>{notMarkedPrerequisites.length
        ? (ar ? `متطلبات مباشرة غير محددة كمكتملة أو معفاة: ${notMarkedPrerequisites.length}` : `Direct prerequisites not marked complete or exempted: ${notMarkedPrerequisites.length}`)
        : course.prerequisite_coverage_complete
          ? (ar ? 'كل المتطلبات المباشرة المسجلة محددة كمكتملة أو معفاة.' : 'All recorded direct prerequisites are marked completed or exempted.')
          : (ar ? 'لا توجد متطلبات مباشرة غير محددة ضمن القائمة المتاحة؛ لكن تغطية المتطلبات غير مكتملة.' : 'No known direct prerequisites remain unmarked, but prerequisite coverage is incomplete.')}</strong>
      <span>{ar ? 'هذه حالة الاختيارات المسجلة فقط ولا تحسم الأهلية.' : 'This reflects recorded selections only and does not determine eligibility.'}</span>
      {notMarkedPrerequisites.map((id) => <button type="button" key={id} onClick={() => onSelect(id)}><bdi dir="ltr">{id}</bdi> · {courseName(byId.get(id) ?? course, locale)}</button>)}
      {!course.prerequisite_coverage_complete && <em>{ar ? 'قد توجد متطلبات إضافية غير معروضة بسبب نقص التغطية.' : 'Additional prerequisites may be missing from the incomplete catalog coverage.'}</em>}
    </section>
    <div className={styles.relations}>
      {relationshipList(ar ? 'المتطلبات السابقة' : 'Prerequisites', prerequisites)}
      {relationshipList(ar ? 'المقررات التابعة' : 'Dependent courses', dependents)}
    </div>
    {coreCheck && <section className={styles.coreConditions} aria-label={ar ? 'شروط Core الإضافية' : 'Additional Core conditions'}>
      <h3>{ar ? 'شروط أكاديمية إضافية من Core' : 'Additional academic conditions from Core'}</h3>
      {coreCheck.unmet_conditions?.length ? <ul>{coreCheck.unmet_conditions.map((condition, index) => <li key={`${condition.code}-${index}`}><bdi dir="ltr">{condition.code}</bdi> · {condition.status === 'unknown' ? (ar ? 'غير معروف' : 'Unknown') : (ar ? 'غير مستوفى' : 'Not met')} — {condition.reason}</li>)}</ul> : <p>{ar ? 'لا توجد شروط إضافية غير مستوفاة في آخر فحص حديث.' : 'No unmet additional conditions were reported by the latest fresh Core check.'}</p>}
    </section>}
    <Link className={styles.detailLink} state={{ from: '/workspace/tree' }} to={`/workspace/course/${course.course_id}`}>{ar ? 'فتح تفاصيل المقرر ←' : 'Open S09 course details →'}</Link>
    <div className={styles.advisorHandoff}>
      <Link to="/workspace/advisor" state={{ course_context: { course_id: course.course_id } }}>{ar ? 'اسأل المساعد الذكي' : 'Ask AI Advisor'}</Link>
    </div>
    <p className={styles.detailDisclaimer}>{ar ? 'العلاقات المسجلة لا تحسم الأهلية؛ يحددها Core.' : 'Recorded relationships do not determine eligibility; Core remains authoritative.'}</p>
  </aside>;
}

function StatePage({ locale, title, message, onRetry }: { locale: Locale; title: string; message?: string; onRetry?: () => void }) {
  return <section className={styles.statePage} role={message ? 'alert' : 'status'}><h1>{title}</h1>{message && <p>{message}</p>}{onRetry && <Button onClick={onRetry}>{locale === 'ar' ? 'إعادة المحاولة' : 'Retry'}</Button>}</section>;
}
