import { useMemo } from 'react';
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom';
import { useAppState } from '../../app/state/useAppState';
import { Button } from '../../components/ui/Button';
import { Icon } from '../../components/ui/Icon';
import type { CatalogCourse, Locale } from '../../lib/contracts';
import { courseName, getCourseConnections } from '../course-tree/courseTreeModel';
import styles from './CourseDetails.module.css';

export function CourseDetailsPage() {
  const { courseId = '' } = useParams<{ courseId: string }>();
  const navigate = useNavigate();
  const location = useLocation();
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
  const course = catalog?.courses.find((item) => item.course_id === courseId) ?? null;
  const connections = useMemo(
    () => course && catalog ? getCourseConnections(course.course_id, catalog.courses) : { prerequisites: [], dependents: [] },
    [course, catalog],
  );
  const exempted = academicRecord.context.exempted_course_ids?.includes(courseId) ?? false;
  const completed = selection.completed.includes(courseId);
  const desired = selection.desired.includes(courseId);

  const closeDetails = () => {
    if (location.state && typeof location.state === 'object' && 'from' in location.state) navigate(-1);
    else navigate('/workspace/tree');
  };

  if (catalogLoading) return <LoadingState locale={locale} />;
  if (catalogError) return <ErrorState locale={locale} message={catalogError} onRetry={() => void reloadCatalog()} />;
  if (!catalog) return <EmptyState locale={locale} />;
  if (!course) return <UnknownCourseState locale={locale} courseId={courseId} />;

  return <article className={styles.page}>
    <div className={styles.topbar}>
      <button className={styles.backButton} type="button" onClick={closeDetails}><Icon name="arrow" />{ar ? 'العودة' : 'Back'}</button>
      <span className={styles.routeHint}>{ar ? 'تفاصيل المقرر' : 'COURSE DETAILS'}</span>
    </div>

    <header className={styles.hero} dir={ar ? 'rtl' : 'ltr'}>
      <div className={styles.heroCopy}>
        <p className={styles.kicker}>{ar ? 'معلومات من الفهرس المراجع' : 'REVIEWED CATALOG FACTS'}</p>
        <div className={styles.idLine}><bdi dir="ltr">{course.course_id}</bdi><span>{course.category}</span></div>
        <h1>{courseName(course, locale)}</h1>
        <p className={styles.credits}>{course.credits === null ? (ar ? 'الساعات غير محددة' : 'Credits unavailable') : `${course.credits} ${ar ? 'ساعات معتمدة' : 'credits'}`}</p>
        <div className={styles.badges} aria-label={ar ? 'حالة الاختيار' : 'Selection state'}>
          {completed && <span className={styles.completed}>{ar ? 'مكتمل في خطتك' : 'Completed in your plan'}</span>}
          {desired && <span className={styles.desired}>{ar ? 'مضاف كمقرر مرغوب' : 'Added as desired'}</span>}
          {exempted && <span className={styles.exempted}>{ar ? 'إعفاء مسجل' : 'Exemption recorded'}</span>}
          {!course.prerequisite_coverage_complete && <span className={styles.review}>{ar ? 'تغطية المتطلبات تحتاج مراجعة' : 'Prerequisite coverage needs review'}</span>}
        </div>
      </div>
      <div className={styles.heroMark}><Icon name="book" /></div>
    </header>

    <div className={styles.notice}><Icon name="info" /><span>{ar ? 'هذه معلومات الفهرس فقط؛ لا يقرر هذا العرض الأهلية أو التسجيل.' : 'Catalog facts only. This view does not calculate eligibility or enrollment.'}</span></div>

    <section className={styles.actions} aria-label={ar ? 'إجراءات المقرر' : 'Course actions'}>
      <Button onClick={() => completed ? removeCompletedCourse(course.course_id) : addCompletedCourse(course.course_id)}>{completed ? (ar ? 'إزالة من المكتمل' : 'Remove completed') : (ar ? 'تحديد كمكتمل' : 'Mark completed')}</Button>
      <Button variant="secondary" onClick={() => toggleDesired(course.course_id)}>{desired ? (ar ? 'إزالة من المرغوب' : 'Remove desired') : (ar ? 'إضافة إلى المرغوب' : 'Add desired')}</Button>
      <Link className={styles.treeLink} to="/workspace/tree">{ar ? 'فتح شجرة المقررات' : 'Open course tree'} <Icon name="arrow" /></Link>
    </section>

    <section className={styles.contentGrid}>
      <div className={styles.panel}>
        <div className={styles.panelHeading}><h2>{ar ? 'المتطلبات والعلاقات' : 'Prerequisites and relationships'}</h2><p>{ar ? 'العلاقات المباشرة كما وردت في الفهرس.' : 'Direct relationships from the reviewed catalog.'}</p></div>
        <RelationSection title={ar ? 'المتطلبات السابقة' : 'Prerequisites'} ids={connections.prerequisites} courses={catalog.courses} locale={locale} empty={course.prerequisite_coverage_complete ? (ar ? 'لا توجد متطلبات مسجلة.' : 'No prerequisites are listed.') : (ar ? 'قائمة المتطلبات غير مكتملة؛ لا يمكن اعتبار الفراغ دليلًا على عدم وجود متطلبات.' : 'The prerequisite list is incomplete; an empty list is not proof that none exist.')} />
        <RelationSection title={ar ? 'المقررات التابعة' : 'Dependent courses'} ids={connections.dependents} courses={catalog.courses} locale={locale} empty={ar ? 'لا توجد مقررات تابعة ظاهرة.' : 'No dependent courses are listed.'} />
      </div>
      <aside className={styles.panel}>
        <div className={styles.panelHeading}><h2>{ar ? 'حالة بيانات المقرر' : 'Catalog record status'}</h2><p>{ar ? 'شفافية حول اكتمال المعلومات.' : 'Transparency about record completeness.'}</p></div>
        <dl className={styles.facts}>
          <div><dt>{ar ? 'حالة المقرر' : 'Course record'}</dt><dd>{course.review_status === 'verified' ? (ar ? 'مراجع' : 'Reviewed') : (ar ? 'تحتاج مراجعة' : 'Needs review')}</dd></div>
          <div><dt>{ar ? 'تغطية المتطلبات' : 'Prerequisite coverage'}</dt><dd>{course.prerequisite_coverage_complete ? (ar ? 'مكتملة' : 'Complete') : (ar ? 'غير مكتملة' : 'Incomplete')}</dd></div>
          <div><dt>{ar ? 'الحالة الأكاديمية' : 'Academic status'}</dt><dd>{ar ? 'لا يحسبها هذا العرض' : 'Not calculated here'}</dd></div>
        </dl>
      </aside>
    </section>
  </article>;
}

function RelationSection({ title, ids, courses, locale, empty }: { title: string; ids: string[]; courses: CatalogCourse[]; locale: Locale; empty: string }) {
  return <section className={styles.relations}><h3>{title}</h3>{ids.length === 0 ? <p className={styles.emptyRelation}>{empty}</p> : <ul>{ids.map((id) => { const related = courses.find((course) => course.course_id === id); return <li key={id}><Link to={`/workspace/course/${id}`}><bdi dir="ltr">{id}</bdi><span>{related ? courseName(related, locale) : id}</span><Icon name="arrow" /></Link></li>; })}</ul>}</section>;
}

function LoadingState({ locale }: { locale: Locale }) { return <section className={styles.statePage} role="status"><p className={styles.kicker}>{locale === 'ar' ? 'معلومات المقرر' : 'COURSE DETAILS'}</p><h1>{locale === 'ar' ? 'جارٍ تحميل المقرر…' : 'Loading course details…'}</h1><p>{locale === 'ar' ? 'نقرأ الفهرس المراجع للمشروع.' : 'Reading the project-reviewed catalog.'}</p></section>; }
function ErrorState({ locale, message, onRetry }: { locale: Locale; message: string; onRetry: () => void }) { return <section className={styles.statePage} role="alert"><p className={styles.kicker}>{locale === 'ar' ? 'معلومات المقرر' : 'COURSE DETAILS'}</p><h1>{locale === 'ar' ? 'تعذر تحميل المقرر' : 'Could not load course details'}</h1><p>{message}</p><Button onClick={onRetry}>{locale === 'ar' ? 'إعادة المحاولة' : 'Retry'}</Button></section>; }
function EmptyState({ locale }: { locale: Locale }) { return <section className={styles.statePage}><p className={styles.kicker}>{locale === 'ar' ? 'معلومات المقرر' : 'COURSE DETAILS'}</p><h1>{locale === 'ar' ? 'لا يتوفر الفهرس' : 'Catalog unavailable'}</h1><p>{locale === 'ar' ? 'ارجع إلى شجرة المقررات وحاول لاحقًا.' : 'Return to the course tree and try again later.'}</p><Link className={styles.treeLink} to="/workspace/tree">{locale === 'ar' ? 'العودة إلى الشجرة' : 'Back to course tree'} <Icon name="arrow" /></Link></section>; }
function UnknownCourseState({ locale, courseId }: { locale: Locale; courseId: string }) { return <section className={styles.statePage}><p className={styles.kicker}>{locale === 'ar' ? 'معلومات المقرر' : 'COURSE DETAILS'}</p><h1>{locale === 'ar' ? 'المقرر غير موجود' : 'Course not found'}</h1><p>{locale === 'ar' ? `لم نجد ${courseId} في الفهرس المراجع الحالي.` : `Course ${courseId || 'ID'} is not in the current reviewed catalog.`}</p><Link className={styles.treeLink} to="/workspace/tree">{locale === 'ar' ? 'العودة إلى الشجرة' : 'Back to course tree'} <Icon name="arrow" /></Link></section>; }
