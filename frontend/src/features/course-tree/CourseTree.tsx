import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Background,
  Controls,
  Handle,
  MiniMap,
  Position,
  ReactFlow,
  type Edge,
  type Node,
  type NodeProps,
  type ReactFlowInstance,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { useAppState } from '../../app/state/useAppState';
import { Button } from '../../components/ui/Button';
import { Icon } from '../../components/ui/Icon';
import type { CatalogCourse, Locale } from '../../lib/contracts';
import {
  buildCourseEdges,
  filterCourses,
  getCourseConnections,
  layoutCourses,
  prerequisiteCoverageLabel,
} from './courseTreeModel';
import styles from './CourseTree.module.css';

type CourseNodeData = {
  course: CatalogCourse;
  locale: Locale;
  completed: boolean;
  desired: boolean;
  exempted: boolean;
  highlighted: boolean;
  dimmed: boolean;
  onSelect: (courseId: string) => void;
};

type CourseNode = Node<CourseNodeData, 'course'>;

function CourseNodeCard({ data, selected }: NodeProps<CourseNode>) {
  const { course, locale, completed, desired, exempted, highlighted, dimmed, onSelect } = data;
  const name = locale === 'ar' || !course.name_en ? course.name_ar : course.name_en;
  const stateLabel = completed
    ? (locale === 'ar' ? 'مكتمل' : 'Completed')
    : desired
      ? (locale === 'ar' ? 'مرغوب' : 'Desired')
      : exempted
        ? (locale === 'ar' ? 'إعفاء' : 'Exempted')
        : null;

  return <div
    className={`${styles.node} ${selected ? styles.nodeSelected : ''} ${highlighted ? styles.nodeHighlighted : ''} ${dimmed ? styles.nodeDimmed : ''}`}
    dir={locale === 'ar' ? 'rtl' : 'ltr'}
    tabIndex={0}
    role="button"
    aria-label={`${course.course_id} ${name}`}
    onClick={() => onSelect(course.course_id)}
    onKeyDown={(event) => {
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        onSelect(course.course_id);
      }
    }}
  >
    <Handle type="target" position={Position.Left} aria-label="Prerequisite input" />
    <div className={styles.nodeTopline}>
      <bdi className={styles.courseId} dir="ltr">{course.course_id}</bdi>
      <span className={styles.category}>{course.category}</span>
    </div>
    <strong className={styles.nodeName}>{name}</strong>
    <div className={styles.nodeMeta}>
      <span>{course.credits === null ? (locale === 'ar' ? 'الساعات غير محددة' : 'Credits unavailable') : `${course.credits} ${locale === 'ar' ? 'ساعات' : 'credits'}`}</span>
      {course.prerequisite_ids.length > 0 && <span>{course.prerequisite_ids.length} {locale === 'ar' ? 'متطلب' : 'prereq.'}</span>}
    </div>
    <div className={styles.nodeStatus}>
      {stateLabel && <span className={styles.selectionState}>{stateLabel}</span>}
      {!course.prerequisite_coverage_complete && <span className={styles.reviewState}>{prerequisiteCoverageLabel(locale)}</span>}
    </div>
    <Handle type="source" position={Position.Right} aria-label="Dependent course output" />
  </div>;
}

const nodeTypes = { course: CourseNodeCard };

export function CourseTreePage() {
  const {
    locale,
    selection,
    academicRecord,
    catalog,
    catalogError,
    catalogLoading,
    reloadCatalog,
    addCompletedCourse,
    removeCompletedCourse,
    toggleDesired,
  } = useAppState();
  const ar = locale === 'ar';
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState('all');
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [focusMode, setFocusMode] = useState(false);
  const [flow, setFlow] = useState<ReactFlowInstance<CourseNode, Edge> | null>(null);
  const [fitAfterReset, setFitAfterReset] = useState(false);

  const courses = useMemo(() => catalog?.courses ?? [], [catalog]);
  const categories = useMemo(() => [...new Set(courses.map((course) => course.category))].sort(), [courses]);
  const visibleCourses = useMemo(() => filterCourses(courses, query, category), [courses, query, category]);
  const layout = useMemo(() => layoutCourses(visibleCourses), [visibleCourses]);
  const selectedCourse = courses.find((course) => course.course_id === selectedId) ?? null;
  const connections = useMemo(
    () => selectedId ? getCourseConnections(selectedId, courses) : { prerequisites: [], dependents: [] },
    [selectedId, courses],
  );
  const relatedIds = useMemo(
    () => new Set(selectedId ? [selectedId, ...connections.prerequisites, ...connections.dependents] : []),
    [selectedId, connections],
  );
  const exemptedIds = useMemo(() => new Set(academicRecord.context.exempted_course_ids ?? []), [academicRecord.context.exempted_course_ids]);
  const edges = useMemo(() => buildCourseEdges(visibleCourses).map((edge) => ({
    ...edge,
    className: selectedId && (edge.source === selectedId || edge.target === selectedId) ? styles.edgeActive : styles.edge,
  })), [visibleCourses, selectedId]);
  const nodes = useMemo<CourseNode[]>(() => layout.map(({ id, position }) => {
    const course = visibleCourses.find((item) => item.course_id === id) as CatalogCourse;
    return {
      id,
      type: 'course',
      position,
      selected: selectedId === id,
      data: {
        course,
        locale,
        completed: selection.completed.includes(id),
        desired: selection.desired.includes(id),
        exempted: exemptedIds.has(id),
        highlighted: relatedIds.has(id),
        dimmed: focusMode && Boolean(selectedId) && !relatedIds.has(id),
        onSelect: setSelectedId,
      },
      sourcePosition: Position.Right,
      targetPosition: Position.Left,
    };
  }), [layout, visibleCourses, locale, selection, exemptedIds, relatedIds, focusMode, selectedId]);

  useEffect(() => {
    if (!fitAfterReset || !flow) return undefined;
    const frame = window.requestAnimationFrame(() => {
      flow.fitView({ padding: 0.15, duration: 220 });
      setFitAfterReset(false);
    });
    return () => window.cancelAnimationFrame(frame);
  }, [fitAfterReset, flow, layout]);

  const relationCount = courses.reduce((sum, course) => sum + course.prerequisite_ids.length, 0);
  const selectedIsCompleted = selectedId ? selection.completed.includes(selectedId) : false;
  const selectedIsDesired = selectedId ? selection.desired.includes(selectedId) : false;
  const displayedPrerequisites = connections.prerequisites;
  const displayedDependents = connections.dependents;

  if (catalogLoading) return <LoadingState locale={locale} />;
  if (catalogError) return <ErrorState locale={locale} message={catalogError} onRetry={() => void reloadCatalog()} />;
  if (!catalog || courses.length === 0) return <EmptyState locale={locale} />;

  return <article className={styles.page}>
    <div className={styles.breadcrumb}>{ar ? 'مساحة العمل' : 'WORKSPACE'} <span>/</span> {ar ? 'شجرة المقررات' : 'COURSE TREE'}</div>
    <header className={styles.header}>
      <div>
        <p className={styles.kicker}>{ar ? 'العلاقات الأكاديمية' : 'CURRICULUM RELATIONSHIPS'}</p>
        <h1>{ar ? 'شجرة المقررات' : 'Course tree'}</h1>
        <p className={styles.intro}>{ar ? 'استكشف المقررات ومتطلباتها السابقة من الفهرس المراجع للمشروع.' : 'Explore courses and their prerequisites from the project-reviewed catalog.'}</p>
      </div>
      <div className={styles.headerStats} aria-label={ar ? 'إحصاءات الفهرس' : 'Catalog statistics'}>
        <strong>{courses.length}<small>{ar ? 'مقرر' : 'courses'}</small></strong>
        <strong>{relationCount}<small>{ar ? 'علاقة' : 'links'}</small></strong>
      </div>
    </header>

    <div className={styles.notice}><Icon name="info" /><span>{ar ? 'للاسترشاد فقط. الفهرس المراجع للمشروع ليس سياسة تسجيل رسمية ولا يتحقق من المقاعد أو ملاءمة الجدول.' : catalog.advisory_notice}</span></div>

    <section className={styles.toolbar} aria-label={ar ? 'أدوات شجرة المقررات' : 'Course tree tools'}>
      <label className={styles.search}>
        <span>{ar ? 'بحث' : 'Search'}</span>
        <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder={ar ? 'اسم المقرر أو رقمه' : 'Course name or ID'} />
      </label>
      <label className={styles.filter}>
        <span>{ar ? 'الفئة' : 'Category'}</span>
        <select value={category} onChange={(event) => setCategory(event.target.value)}>
          <option value="all">{ar ? 'كل الفئات' : 'All categories'}</option>
          {categories.map((item) => <option key={item} value={item}>{item}</option>)}
        </select>
      </label>
      <label className={styles.checkbox}><input type="checkbox" checked={focusMode} onChange={(event) => setFocusMode(event.target.checked)} /> <span>{ar ? 'وضع التركيز' : 'Focus mode'}</span></label>
      <div className={styles.viewActions}>
        <Button variant="secondary" onClick={() => flow?.fitView({ padding: 0.15, duration: 220 })}>{ar ? 'ملاءمة العرض' : 'Fit view'}</Button>
        <Button variant="quiet" onClick={() => { setQuery(''); setCategory('all'); setSelectedId(null); setFocusMode(false); setFitAfterReset(true); }}>{ar ? 'إعادة ضبط' : 'Reset'}</Button>
      </div>
    </section>

    <div className={styles.resultsSummary} role="status">{ar ? `عرض ${visibleCourses.length} من ${courses.length} مقرر` : `Showing ${visibleCourses.length} of ${courses.length} courses`}</div>

    <section className={styles.workspace} aria-label={ar ? 'منطقة الشجرة والتفاصيل' : 'Tree and details workspace'}>
      <div className={styles.graphPanel}>
        <div className={styles.panelHeader}><div><h2>{ar ? 'العلاقات' : 'Relationships'}</h2><p>{ar ? 'السهم يتجه من المتطلب السابق إلى المقرر التابع.' : 'Arrows point from a prerequisite to its dependent course.'}</p></div><span className={styles.legend}><i className={styles.legendLine} />{ar ? 'متطلب سابق' : 'Prerequisite'}</span></div>
        {visibleCourses.length === 0 ? <p className={styles.noResults}>{ar ? 'لا توجد مقررات تطابق البحث الحالي.' : 'No courses match the current search.'}</p> : <div className={styles.flowCanvas}>
          <ReactFlow<CourseNode, Edge>
            nodes={nodes}
            edges={edges}
            nodeTypes={nodeTypes}
            onInit={setFlow}
            onNodeClick={(_, node) => setSelectedId(node.id)}
            onPaneClick={() => setSelectedId(null)}
            defaultViewport={{ x: 24, y: 20, zoom: 0.62 }}
            fitView={false}
            minZoom={0.25}
            maxZoom={1.5}
            nodesConnectable={false}
            nodesFocusable
            edgesFocusable={false}
            aria-label={ar ? 'رسم شجرة المقررات' : 'Course prerequisite graph'}
          >
            <Background color="#dce7df" gap={24} size={1} />
            <Controls showInteractive={false} position="bottom-left" />
            <MiniMap pannable zoomable nodeColor={(node) => node.data?.dimmed ? '#d8e2db' : '#166534'} maskColor="rgba(248,250,247,.75)" />
          </ReactFlow>
        </div>}
        <div className={styles.listAlternative}>
          <h3>{ar ? 'قائمة قابلة للوحة المفاتيح' : 'Keyboard-accessible list'}</h3>
          <div className={styles.courseList} role="listbox" aria-label={ar ? 'قائمة المقررات' : 'Course list'}>
            {visibleCourses.map((course) => <button key={course.course_id} type="button" role="option" aria-selected={selectedId === course.course_id} className={`${styles.listRow} ${selectedId === course.course_id ? styles.listRowSelected : ''}`} onClick={() => setSelectedId(course.course_id)}>
              <bdi dir="ltr">{course.course_id}</bdi><span dir={ar ? 'rtl' : 'ltr'}>{ar ? course.name_ar : (course.name_en || course.name_ar)}</span><small>{course.category}</small>
            </button>)}
          </div>
        </div>
      </div>
      <aside className={styles.detailsPanel} aria-live="polite">
        {selectedCourse ? <CourseDetails
          course={selectedCourse}
          locale={locale}
          completed={selectedIsCompleted}
          desired={selectedIsDesired}
          exempted={exemptedIds.has(selectedCourse.course_id)}
          prerequisites={displayedPrerequisites}
          dependents={displayedDependents}
          courses={courses}
          onSelect={setSelectedId}
          onCompleted={() => selectedIsCompleted ? removeCompletedCourse(selectedCourse.course_id) : addCompletedCourse(selectedCourse.course_id)}
          onDesired={() => toggleDesired(selectedCourse.course_id)}
        /> : <div className={styles.detailEmpty}><span className={styles.detailMark}><Icon name="tree" /></span><h2>{ar ? 'اختر مقررًا' : 'Select a course'}</h2><p>{ar ? 'اختر عقدة أو عنصرًا من القائمة لرؤية بياناته وروابطه المباشرة.' : 'Choose a node or list item to inspect its catalog facts and direct relationships.'}</p></div>}
      </aside>
    </section>
  </article>;
}

function CourseDetails({ course, locale, completed, desired, exempted, prerequisites, dependents, courses, onSelect, onCompleted, onDesired }: {
  course: CatalogCourse;
  locale: Locale;
  completed: boolean;
  desired: boolean;
  exempted: boolean;
  prerequisites: string[];
  dependents: string[];
  courses: CatalogCourse[];
  onSelect: (courseId: string) => void;
  onCompleted: () => void;
  onDesired: () => void;
}) {
  const ar = locale === 'ar';
  const name = ar || !course.name_en ? course.name_ar : course.name_en;
  const relatedName = (id: string) => {
    const related = courses.find((item) => item.course_id === id);
    return related ? (ar || !related.name_en ? related.name_ar : related.name_en) : id;
  };
  return <div className={styles.detailContent}>
    <div className={styles.detailEyebrow}><bdi dir="ltr">{course.course_id}</bdi><span>{course.category}</span></div>
    <h2 dir={ar ? 'rtl' : 'ltr'}>{name}</h2>
    <p className={styles.detailCredits}>{course.credits === null ? (ar ? 'الساعات غير محددة' : 'Credits unavailable') : `${course.credits} ${ar ? 'ساعات معتمدة' : 'credits'}`}</p>
    <div className={styles.badges}>
      {completed && <span className={styles.badgeCompleted}>{ar ? 'مكتمل في خطتك' : 'Completed in your plan'}</span>}
      {desired && <span className={styles.badgeDesired}>{ar ? 'مضاف كمقرر مرغوب' : 'Added as desired'}</span>}
      {exempted && <span className={styles.badgeExempted}>{ar ? 'إعفاء مسجل' : 'Exemption recorded'}</span>}
      {!course.prerequisite_coverage_complete && <span className={styles.badgeReview}>{prerequisiteCoverageLabel(locale)}</span>}
    </div>
    <div className={styles.detailActions}>
      <Button onClick={onCompleted}>{completed ? (ar ? 'إزالة من المكتمل' : 'Remove completed') : (ar ? 'تحديد كمكتمل' : 'Mark completed')}</Button>
      <Button variant="secondary" onClick={onDesired}>{desired ? (ar ? 'إزالة من المرغوب' : 'Remove desired') : (ar ? 'إضافة إلى المرغوب' : 'Add desired')}</Button>
      <Link className={styles.detailLink} state={{ from: '/workspace/tree' }} to={`/workspace/course/${course.course_id}`}>{ar ? 'فتح تفاصيل المقرر' : 'Open course details'} <Icon name="arrow" /></Link>
    </div>
    <div className={styles.relations}>
      <RelationList title={ar ? 'المتطلبات السابقة' : 'Prerequisites'} empty={ar ? 'لا توجد متطلبات مسجلة.' : 'No recorded prerequisites.'} ids={prerequisites} names={relatedName} onSelect={onSelect} />
      <RelationList title={ar ? 'المقررات التابعة' : 'Dependent courses'} empty={ar ? 'لا توجد مقررات تابعة ظاهرة.' : 'No visible dependent courses.'} ids={dependents} names={relatedName} onSelect={onSelect} />
    </div>
    <p className={styles.detailDisclaimer}>{ar ? 'هذه بيانات الفهرس فقط؛ لا يقرر هذا العرض الأهلية ولا التسجيل.' : 'Catalog facts only. This view does not calculate eligibility or enrollment.'}</p>
  </div>;
}

function RelationList({ title, empty, ids, names, onSelect }: { title: string; empty: string; ids: string[]; names: (id: string) => string; onSelect: (courseId: string) => void }) {
  return <section className={styles.relationSection}><h3>{title}</h3>{ids.length === 0 ? <p className={styles.relationEmpty}>{empty}</p> : <ul>{ids.map((id) => <li key={id}><button type="button" onClick={() => onSelect(id)}><bdi dir="ltr">{id}</bdi><span>{names(id)}</span></button></li>)}</ul>}</section>;
}

function LoadingState({ locale }: { locale: Locale }) {
  return <section className={styles.statePage} role="status"><p className={styles.kicker}>{locale === 'ar' ? 'العلاقات الأكاديمية' : 'CURRICULUM RELATIONSHIPS'}</p><h1>{locale === 'ar' ? 'جارٍ تحميل شجرة المقررات…' : 'Loading course tree…'}</h1><p>{locale === 'ar' ? 'نقرأ الفهرس المراجع للمشروع.' : 'Reading the project-reviewed catalog.'}</p></section>;
}

function ErrorState({ locale, message, onRetry }: { locale: Locale; message: string; onRetry: () => void }) {
  return <section className={styles.statePage} role="alert"><p className={styles.kicker}>{locale === 'ar' ? 'العلاقات الأكاديمية' : 'CURRICULUM RELATIONSHIPS'}</p><h1>{locale === 'ar' ? 'تعذر تحميل شجرة المقررات' : 'Could not load course tree'}</h1><p>{message}</p><Button onClick={onRetry}>{locale === 'ar' ? 'إعادة المحاولة' : 'Retry'}</Button></section>;
}

function EmptyState({ locale }: { locale: Locale }) {
  return <section className={styles.statePage}><p className={styles.kicker}>{locale === 'ar' ? 'العلاقات الأكاديمية' : 'CURRICULUM RELATIONSHIPS'}</p><h1>{locale === 'ar' ? 'لا توجد مقررات' : 'No courses available'}</h1><p>{locale === 'ar' ? 'لم يعرض الفهرس أي مقررات قابلة للاستكشاف.' : 'The reviewed catalog returned no courses to explore.'}</p></section>;
}
