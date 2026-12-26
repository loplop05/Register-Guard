import { Link } from 'react-router-dom';
import { useAppState } from '../../app/state/useAppState';
import { Button } from '../../components/ui/Button';
import { StatusBadge } from '../../components/ui/StatusBadge';
import type { CatalogCourse, CourseCheck, Locale } from '../../lib/contracts';
import { courseName } from '../course-tree/courseTreeModel';
import styles from './Results.module.css';

const detailsReturnState = { from: '/workspace/results' };
const PILOT_ADVISORY_NOTICE = 'Advisory only. This project-reviewed pilot catalog is not official registration policy and does not check seats or timetable fit.';
const PILOT_ADVISORY_NOTICE_AR = 'للإرشاد فقط. هذا فهرس تجريبي راجعه المشروع، وليس سياسة تسجيل رسمية، ولا يتحقق من توفر المقاعد أو ملاءمة الجدول.';
const CORE_REASON_TRANSLATIONS_AR: Record<string, string> = {
  'Complete prerequisite coverage confirmed.': 'تم تأكيد اكتمال تغطية المتطلبات السابقة.',
  'Course has confirmed complete coverage and no applicable prerequisite rule.': 'تم تأكيد اكتمال التغطية وعدم وجود متطلب سابق ينطبق على المقرر.',
  'Verified course currently eligible under the pilot catalog rules.': 'المقرر مستوفٍ حاليًا وفق قواعد الخطة التجريبية المراجعة.',
};

export function ResultsPage() {
  const {
    locale, selection, catalog, auditResult, isAuditResultFresh,
    eligibilityLoading, eligibilityError, checkEligibility,
  } = useAppState();
  const ar = locale === 'ar';
  const names = new Map((catalog?.courses ?? []).map((course) => [course.course_id, course]));
  const checks = isAuditResultFresh ? auditResult?.checks ?? [] : [];
  const alternatives = isAuditResultFresh ? auditResult?.alternatives ?? [] : [];
  const hasResults = isAuditResultFresh && auditResult !== null;

  return <article className={styles.page}>
    <div className={styles.breadcrumb}>{ar ? 'مساحة العمل / النتائج' : 'WORKSPACE / RESULTS'}</div>
    <header className={styles.header}><div><p className={styles.kicker}>{ar ? 'فحص الأهلية' : 'ELIGIBILITY CHECK'}</p><h1>{ar ? 'نتائج الفحص' : 'Eligibility results'}</h1><p>{ar ? 'اقرأ حالة كل مقرر وسببها قبل تعديل خطتك.' : 'Review each course status and its reason before changing your plan.'}</p></div>{hasResults && <span className={styles.count}>{checks.length} {ar ? 'نتائج' : 'results'}</span>}</header>
    <div className={styles.notice}>{ar ? 'هذه نتائج استشارية من قواعد المشروع المتاحة. لا تتحقق الأداة من المقاعد أو تعارض الجدول أو قرار التسجيل الرسمي.' : 'These are advisory results from available project rules. Seat availability, timetable conflicts, and official registration are not checked.'}</div>

    {!hasResults && <section className={styles.empty} aria-labelledby="empty-title"><h2 id="empty-title">{ar ? 'لا توجد نتائج حديثة لعرضها' : 'No current results to show'}</h2><p>{selection.desired.length === 0 ? (ar ? 'أضف مقررات مرغوبة في المخطط ثم شغّل الفحص.' : 'Add desired courses in the planner, then run a check.') : (ar ? 'تغيّرت اختياراتك أو لم يكتمل الفحص. شغّل الفحص من جديد.' : 'Your selections changed or the check did not finish. Run it again.')}</p><Link to="/workspace/planner">{ar ? 'العودة إلى المخطط' : 'Back to planner'}</Link></section>}

    {hasResults && <>
      <section aria-labelledby="checks-title"><div className={styles.sectionHead}><h2 id="checks-title">{ar ? 'المقررات المطلوبة' : 'Requested courses'}</h2><span>{checks.length}</span></div><div className={styles.checks}>{checks.map((check) => <ResultCard key={check.course_id} check={check} course={names.get(check.course_id)} names={names} locale={locale}/>)}</div></section>
      <section className={styles.alternatives} aria-labelledby="alternatives-title"><div className={styles.sectionHead}><h2 id="alternatives-title">{ar ? 'بدائل مقترحة للمراجعة' : 'Alternatives to review'}</h2><span>{alternatives.length}</span></div><p>{ar ? 'هذه اقتراحات من الـCore، وليست موافقة تسجيل. افحص أي بديل قبل إضافته إلى خطتك.' : 'These are Core suggestions, not registration approval. Check any alternative before adding it to your plan.'}</p>{alternatives.length === 0 ? <p className={styles.muted}>{ar ? 'لا توجد بدائل في هذه النتيجة.' : 'No alternatives in this result.'}</p> : <ul>{alternatives.map((item) => <li key={item.course_id}><div><CourseLabel id={item.course_id} course={names.get(item.course_id)} locale={locale}/><p><LocalizedCoreReason reason={item.reason} locale={locale}/></p></div><Link to={`/workspace/course/${item.course_id}`} state={detailsReturnState}>{ar ? 'تفاصيل' : 'Details'}</Link></li>)}</ul>}</section>
      <p className={styles.source} lang={ar && auditResult.advisory_notice === PILOT_ADVISORY_NOTICE ? 'ar' : 'en'} dir={ar && auditResult.advisory_notice === PILOT_ADVISORY_NOTICE ? 'rtl' : 'ltr'}>
        {ar && auditResult.advisory_notice === PILOT_ADVISORY_NOTICE ? PILOT_ADVISORY_NOTICE_AR : auditResult.advisory_notice}
      </p>
    </>}

    <div className={styles.actions}><Link to="/workspace/planner">{ar ? 'تعديل المخطط' : 'Edit plan'}</Link>{selection.desired.length > 0 && <Button type="button" variant="secondary" disabled={eligibilityLoading} onClick={() => void checkEligibility()}>{eligibilityLoading ? (ar ? 'جارٍ الفحص…' : 'Checking…') : (ar ? 'إعادة الفحص' : 'Run check again')}</Button>}</div>
    {eligibilityError && <p className={styles.error} role="alert">{eligibilityError}</p>}
  </article>;
}

function ResultCard({ check, course, names, locale }: { check: CourseCheck; course?: CatalogCourse; names: Map<string, CatalogCourse>; locale: Locale }) {
  const ar = locale === 'ar';
  return <article className={styles.card}>
    <div className={styles.cardHead}><CourseLabel id={check.course_id} course={course} locale={locale}/><StatusBadge status={check.status} locale={locale}/></div>
    <p className={styles.reason}><LocalizedCoreReason reason={check.reason} locale={locale}/></p>
    {check.missing_prerequisites.length > 0 && <section className={styles.detail}><h3>{ar ? 'متطلبات سابقة غير مستوفاة' : 'Missing prerequisites'}</h3><ul>{check.missing_prerequisites.map((id) => <li key={id}><Link to={`/workspace/course/${id}`} state={detailsReturnState}><bdi dir="ltr">{id}</bdi> · {names.has(id) ? courseName(names.get(id)!, locale) : (ar ? 'مقرر غير موجود في الفهرس الحالي' : 'Course not in current catalog')}</Link></li>)}</ul></section>}
    {(check.unmet_conditions?.length ?? 0) > 0 && <section className={styles.detail}><h3>{ar ? 'شروط تحتاج انتباهك' : 'Conditions to review'}</h3><ul>{check.unmet_conditions?.map((condition, index) => <li key={`${condition.code}-${index}`}><span className={condition.status === 'failed' ? styles.failed : styles.unknown}>{condition.status === 'failed' ? (ar ? 'غير مستوفى' : 'Not met') : (ar ? 'غير معروف' : 'Unknown')}</span><LocalizedCoreReason reason={condition.reason} locale={locale}/></li>)}</ul></section>}
    <Link className={styles.detailsLink} to={`/workspace/course/${check.course_id}`} state={detailsReturnState}>{ar ? 'تفاصيل المقرر' : 'Course details'}</Link>
  </article>;
}

function CourseLabel({ id, course, locale }: { id: string; course?: CatalogCourse; locale: Locale }) {
  return <div className={styles.courseLabel}><bdi dir="ltr">{id}</bdi><strong lang={locale === 'ar' || !course?.name_en ? 'ar' : 'en'}>{course ? courseName(course, locale) : (locale === 'ar' ? 'مقرر غير موجود في الفهرس الحالي' : 'Course not in current catalog')}</strong></div>;
}

function LocalizedCoreReason({ reason, locale }: { reason: string; locale: Locale }) {
  if (locale !== 'ar') return <span lang="en" dir="ltr">{reason}</span>;

  const missingPrerequisite = /^Missing verified prerequisite: ([0-9]{7})\.$/.exec(reason);
  if (missingPrerequisite) {
    return <span lang="ar" dir="rtl">المتطلب السابق الموثق غير مستوفى: <bdi dir="ltr">{missingPrerequisite[1]}</bdi>.</span>;
  }

  const completedPrerequisite = /^Complete prerequisite coverage confirmed\. Verified prerequisite completed: ([0-9]{7})\.$/.exec(reason);
  if (completedPrerequisite) {
    return <span lang="ar" dir="rtl">تم تأكيد اكتمال تغطية المتطلبات السابقة. تم استيفاء المتطلب السابق الموثق: <bdi dir="ltr">{completedPrerequisite[1]}</bdi>.</span>;
  }

  const exemptedPrerequisite = /^Complete prerequisite coverage confirmed\. Verified prerequisite satisfied by placement exemption: ([0-9]{7})\.$/.exec(reason);
  if (exemptedPrerequisite) {
    return <span lang="ar" dir="rtl">تم تأكيد اكتمال تغطية المتطلبات السابقة. استُوفي المتطلب السابق من خلال إعفاء امتحان المستوى: <bdi dir="ltr">{exemptedPrerequisite[1]}</bdi>.</span>;
  }

  const translation = CORE_REASON_TRANSLATIONS_AR[reason];
  return translation
    ? <span lang="ar" dir="rtl">{translation}</span>
    : <span lang="en" dir="ltr">{reason}</span>;
}
