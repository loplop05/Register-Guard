import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { useAppState } from '../../app/state/useAppState';
import { Button } from '../../components/ui/Button';
import { Icon } from '../../components/ui/Icon';
import type { CatalogCourse } from '../../lib/contracts';
import { courseName, filterCourses } from '../course-tree/courseTreeModel';
import { sortCourses, type CompletedSort } from './completedModel';
import styles from './CompletedCourses.module.css';

export function CompletedCoursesPage() {
  const {
    locale,
    selection,
    catalog,
    catalogError,
    catalogLoading,
    reloadCatalog,
    addCompletedCourse,
    removeCompletedCourse,
  } = useAppState();
  const ar = locale === 'ar';
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState('all');
  const [sortBy, setSortBy] = useState<CompletedSort>('name');
  const [pendingIds, setPendingIds] = useState<string[]>([]);
  const [undo, setUndo] = useState<{ courseId: string; desiredAtRemoval: boolean } | null>(null);
  const [undoMessage, setUndoMessage] = useState<string | null>(null);

  const courses = useMemo(() => catalog?.courses ?? [], [catalog]);
  const categories = useMemo(() => [...new Set(courses.map((course) => course.category))].sort(), [courses]);
  const completedIds = useMemo(() => new Set(selection.completed), [selection.completed]);
  const matchingCourses = useMemo(() => filterCourses(courses, query, category), [courses, query, category]);
  const completedCourses = useMemo(() => sortCourses(matchingCourses.filter((course) => completedIds.has(course.course_id)), sortBy, locale), [matchingCourses, completedIds, sortBy, locale]);
  const availableCourses = useMemo(() => sortCourses(matchingCourses.filter((course) => !completedIds.has(course.course_id)), sortBy, locale), [matchingCourses, completedIds, sortBy, locale]);
  const pendingVisible = pendingIds.filter((id) => availableCourses.some((course) => course.course_id === id));
  const unknownCompletedIds = selection.completed.filter((id) => !courses.some((course) => course.course_id === id) && (!query.trim() || id.includes(query.trim())));
  const hasCompletedFilter = Boolean(query.trim() || category !== 'all');

  const togglePending = (courseId: string) => {
    setPendingIds((current) => current.includes(courseId) ? current.filter((id) => id !== courseId) : [...current, courseId]);
  };

  const addSelected = () => {
    pendingVisible.forEach((courseId) => addCompletedCourse(courseId));
    setPendingIds([]);
  };

  const removeCourse = (courseId: string) => {
    removeCompletedCourse(courseId);
    setUndo({ courseId, desiredAtRemoval: selection.desired.includes(courseId) });
    setUndoMessage(null);
    setPendingIds((current) => current.filter((id) => id !== courseId));
  };

  const restoreRemovedCourse = () => {
    if (!undo) return;
    if (selection.desired.includes(undo.courseId) && !undo.desiredAtRemoval) {
      setUndo(null);
      setUndoMessage(ar ? 'لم تتم الاستعادة لأن اختيارك المرغوب تغيّر.' : 'Undo skipped because this desired selection changed.');
      return;
    }
    addCompletedCourse(undo.courseId);
    setUndo(null);
    setUndoMessage(null);
  };

  if (catalogLoading) return <LoadingState locale={locale} />;
  if (catalogError) return <ErrorState locale={locale} message={catalogError} onRetry={() => void reloadCatalog()} />;
  if (!catalog) return <EmptyCatalogState locale={locale} />;

  return <article className={styles.page}>
    <div className={styles.breadcrumb}>{ar ? 'مساحة العمل' : 'WORKSPACE'} <span>/</span> {ar ? 'المقررات المكتملة' : 'MY COURSES'}</div>
    <header className={styles.header}>
      <div>
        <p className={styles.kicker}>{ar ? 'سجل اختياراتك' : 'YOUR COURSE RECORD'}</p>
        <h1>{ar ? 'المقررات المكتملة' : 'Completed courses'}</h1>
        <p className={styles.intro}>{ar ? 'حدّد المقررات التي أنهيتها فعليًا. يمكنك تعديل اختيارك في أي وقت.' : 'Declare the courses you have actually completed. You can change this selection at any time.'}</p>
      </div>
      <div className={styles.headerStat} aria-label={ar ? 'عدد المقررات المكتملة' : 'Completed course count'}><strong>{selection.completed.length}</strong><span>{ar ? 'مكتملة' : 'completed'}</span></div>
    </header>

    <div className={styles.notice}><Icon name="info" /><span>{ar ? 'هذه اختياراتك الشخصية فقط؛ لا تعني أهلية التسجيل ولا تستبدل التحقق الرسمي.' : 'These are your personal selections only; they do not confirm eligibility or enrollment.'}</span></div>

    {undo && <div className={styles.undo} role="status"><span>{ar ? `تمت إزالة ${undo.courseId}` : `Removed ${undo.courseId}`}</span><button type="button" onClick={restoreRemovedCourse}>{ar ? 'تراجع' : 'Undo'}</button></div>}
    {undoMessage && <div className={styles.undo} role="status">{undoMessage}</div>}

    <section className={styles.toolbar} aria-label={ar ? 'أدوات المقررات' : 'Course tools'}>
      <label className={styles.search}><span>{ar ? 'بحث' : 'Search'}</span><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder={ar ? 'اسم المقرر أو رقمه' : 'Course name or ID'} /></label>
      <label><span>{ar ? 'الفئة' : 'Category'}</span><select value={category} onChange={(event) => setCategory(event.target.value)}><option value="all">{ar ? 'كل الفئات' : 'All categories'}</option>{categories.map((item) => <option key={item} value={item}>{item}</option>)}</select></label>
      <label><span>{ar ? 'ترتيب' : 'Sort'}</span><select value={sortBy} onChange={(event) => setSortBy(event.target.value as CompletedSort)}><option value="name">{ar ? 'الاسم' : 'Name'}</option><option value="id">ID</option><option value="category">{ar ? 'الفئة' : 'Category'}</option></select></label>
      <Link className={styles.treeLink} to="/workspace/tree">{ar ? 'فتح شجرة المقررات' : 'Open course tree'} <Icon name="arrow" /></Link>
    </section>

    <div className={styles.summary} role="status">{ar ? `مكتمل ${selection.completed.length} · ${availableCourses.length} متاح للإضافة` : `${selection.completed.length} completed · ${availableCourses.length} available to add`}</div>

    <section className={styles.columns} aria-label={ar ? 'المقررات المكتملة والمقررات المتاحة' : 'Completed and available courses'}>
      <div className={styles.panel}>
        <div className={styles.panelHeader}><div><h2>{ar ? 'المقررات المكتملة' : 'Completed'}</h2><p>{ar ? 'ما سيُرسل مع طلبك عند الفحص.' : 'Courses included in your next check.'}</p></div><span className={styles.count}>{completedCourses.length}</span></div>
        {completedCourses.length === 0 && unknownCompletedIds.length === 0 ? <EmptyCompleted locale={locale} filtered={hasCompletedFilter} /> : <div className={styles.courseList}>{completedCourses.map((course) => <CompletedRow key={course.course_id} course={course} locale={locale} onRemove={() => removeCourse(course.course_id)} />)}{unknownCompletedIds.map((courseId) => <div className={styles.unknownRow} key={courseId}><bdi dir="ltr">{courseId}</bdi><span>{ar ? 'المقرر غير موجود في الفهرس الحالي' : 'Course is not in the current catalog'}</span><button type="button" onClick={() => removeCourse(courseId)}>{ar ? 'إزالة' : 'Remove'}</button></div>)}</div>}
      </div>

      <div className={styles.panel}>
        <div className={styles.panelHeader}><div><h2>{ar ? 'إضافة من الفهرس' : 'Add from catalog'}</h2><p>{ar ? 'اختر عدة مقررات ثم أضفها دفعة واحدة.' : 'Select several courses, then add them together.'}</p></div><Button variant="secondary" disabled={pendingVisible.length === 0} onClick={addSelected}>{ar ? `إضافة ${pendingVisible.length}` : `Add ${pendingVisible.length}`}</Button></div>
        {availableCourses.length === 0 ? <p className={styles.noResults}>{ar ? 'لا توجد مقررات مطابقة.' : 'No courses match the current filters.'}</p> : <div className={styles.courseList}>{availableCourses.map((course) => <CatalogRow key={course.course_id} course={course} locale={locale} checked={pendingVisible.includes(course.course_id)} onToggle={() => togglePending(course.course_id)} />)}</div>}
      </div>
    </section>
  </article>;
}

function CompletedRow({ course, locale, onRemove }: { course: CatalogCourse; locale: 'en' | 'ar'; onRemove: () => void }) {
  const ar = locale === 'ar';
  return <div className={styles.courseRow}><div className={styles.rowIdentity}><bdi className={styles.courseId} dir="ltr">{course.course_id}</bdi><strong dir={ar ? 'rtl' : 'ltr'}>{courseName(course, locale)}</strong><span>{course.category} · {course.credits === null ? (ar ? 'الساعات غير محددة' : 'Credits unavailable') : `${course.credits} ${ar ? 'ساعات' : 'credits'}`}</span></div><div className={styles.rowActions}><Link state={{ from: '/workspace/completed' }} to={`/workspace/course/${course.course_id}`}>{ar ? 'تفاصيل' : 'Details'}</Link><button type="button" onClick={onRemove}>{ar ? 'إزالة' : 'Remove'}</button></div></div>;
}

function CatalogRow({ course, locale, checked, onToggle }: { course: CatalogCourse; locale: 'en' | 'ar'; checked: boolean; onToggle: () => void }) {
  const ar = locale === 'ar';
  return <div className={`${styles.courseRow} ${checked ? styles.courseRowChecked : ''}`}><input type="checkbox" checked={checked} onChange={onToggle} aria-label={`${ar ? 'إضافة ' : 'Add '}${course.course_id}`} /><div className={styles.rowIdentity}><bdi className={styles.courseId} dir="ltr">{course.course_id}</bdi><strong dir={ar ? 'rtl' : 'ltr'}>{courseName(course, locale)}</strong><span>{course.category} · {course.credits === null ? (ar ? 'الساعات غير محددة' : 'Credits unavailable') : `${course.credits} ${ar ? 'ساعات' : 'credits'}`}</span></div><Link state={{ from: '/workspace/completed' }} to={`/workspace/course/${course.course_id}`}>{ar ? 'تفاصيل' : 'Details'}</Link></div>;
}

function EmptyCompleted({ locale, filtered }: { locale: 'en' | 'ar'; filtered: boolean }) { return <div className={styles.empty}><span className={styles.emptyMark}><Icon name="check" /></span><h3>{filtered ? (locale === 'ar' ? 'لا توجد مطابقة' : 'No matching completed courses') : (locale === 'ar' ? 'لم تضف مقررات مكتملة بعد' : 'No completed courses yet')}</h3><p>{filtered ? (locale === 'ar' ? 'جرّب تغيير البحث أو الفئة.' : 'Try changing the search or category.') : (locale === 'ar' ? 'ابدأ من الفهرس وحدّد المقررات التي أنهيتها.' : 'Start from the catalog and mark the courses you have finished.')}</p>{!filtered && <Link to="/workspace/tree">{locale === 'ar' ? 'استكشاف شجرة المقررات' : 'Explore course tree'} <Icon name="arrow" /></Link>}</div>; }
function LoadingState({ locale }: { locale: 'en' | 'ar' }) { return <section className={styles.statePage} role="status"><p className={styles.kicker}>{locale === 'ar' ? 'سجل اختياراتك' : 'YOUR COURSE RECORD'}</p><h1>{locale === 'ar' ? 'جارٍ تحميل المقررات…' : 'Loading courses…'}</h1><p>{locale === 'ar' ? 'نقرأ الفهرس المراجع للمشروع.' : 'Reading the project-reviewed catalog.'}</p></section>; }
function ErrorState({ locale, message, onRetry }: { locale: 'en' | 'ar'; message: string; onRetry: () => void }) { return <section className={styles.statePage} role="alert"><p className={styles.kicker}>{locale === 'ar' ? 'سجل اختياراتك' : 'YOUR COURSE RECORD'}</p><h1>{locale === 'ar' ? 'تعذر تحميل المقررات' : 'Could not load courses'}</h1><p>{message}</p><Button onClick={onRetry}>{locale === 'ar' ? 'إعادة المحاولة' : 'Retry'}</Button></section>; }
function EmptyCatalogState({ locale }: { locale: 'en' | 'ar' }) { return <section className={styles.statePage}><p className={styles.kicker}>{locale === 'ar' ? 'سجل اختياراتك' : 'YOUR COURSE RECORD'}</p><h1>{locale === 'ar' ? 'لا توجد مقررات' : 'No courses available'}</h1><p>{locale === 'ar' ? 'لم يعرض الفهرس أي مقررات.' : 'The reviewed catalog returned no courses.'}</p></section>; }
