import { useMemo, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAppState } from '../../app/state/useAppState';
import { Button } from '../../components/ui/Button';
import type { AcademicContext, CatalogCourse, Locale } from '../../lib/contracts';
import { courseName, filterCourses } from '../course-tree/courseTreeModel';
import styles from './Planner.module.css';

const EXAMS = ['computer', 'arabic', 'english'] as const;

export function PlannerPage() {
  const {
    locale, selection, catalog, catalogLoading, catalogError, reloadCatalog,
    academicRecord, setAcademicContext, toggleDesired,
    eligibilityLoading, eligibilityError, checkEligibility,
  } = useAppState();
  const navigate = useNavigate();
  const ar = locale === 'ar';
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState('all');
  const [exemptionId, setExemptionId] = useState('');
  const courses = useMemo(() => catalog?.courses ?? [], [catalog]);
  const courseById = useMemo(() => new Map(courses.map((course) => [course.course_id, course])), [courses]);
  const categories = useMemo(() => [...new Set(courses.map((course) => course.category))].sort(), [courses]);
  const matches = useMemo(() => filterCourses(courses, query, category), [courses, query, category]);
  const context = academicRecord.context;
  const exempted = context.exempted_course_ids ?? [];

  const updateContext = (patch: Partial<AcademicContext>) => {
    setAcademicContext({ ...context, ...patch });
  };
  const runCheck = async () => {
    if (selection.desired.length === 0 || eligibilityLoading) return;
    if (await checkEligibility()) navigate('/workspace/results');
  };
  const addExemption = () => {
    if (!exemptionId || exempted.includes(exemptionId)) return;
    updateContext({ exempted_course_ids: [...exempted, exemptionId] });
    setExemptionId('');
  };

  return <article className={styles.page}>
    <div className={styles.breadcrumb}>{ar ? 'مساحة العمل / المخطط' : 'WORKSPACE / PLANNER'}</div>
    <header className={styles.header}>
      <div><p className={styles.kicker}>{ar ? 'اختياراتك' : 'YOUR PLAN'}</p><h1>{ar ? 'مخطط المقررات' : 'Course planner'}</h1><p>{ar ? 'اختر المقررات التي ترغب بفحصها، ثم أضف المعلومات الأكاديمية التي تعرفها.' : 'Choose courses to check, then add the academic facts you know.'}</p></div>
      <div className={styles.count}><strong>{selection.desired.length}</strong><span>{ar ? 'مقرر مرغوب' : 'desired courses'}</span></div>
    </header>
    <p className={styles.notice}>{ar ? 'الاختيارات والمعلومات هنا مدخلة منك لهذه الجلسة فقط. الفحص استشاري ولا يقرر التسجيل الرسمي أو توفر المقاعد.' : 'Your selections and facts stay in this session. The check is advisory and does not decide official registration or seat availability.'}</p>

    <div className={styles.columns}>
      <section className={styles.panel} aria-labelledby="desired-title">
        <div className={styles.panelHead}><div><h2 id="desired-title">{ar ? 'المقررات المرغوبة' : 'Desired courses'}</h2><p>{ar ? 'هذه المقررات ستُرسل للفحص.' : 'These courses will be sent for a check.'}</p></div><span>{selection.desired.length}</span></div>
        {selection.desired.length === 0 ? <div className={styles.empty}><p>{ar ? 'لم تختر مقررات بعد. أضف مقررات من الفهرس أدناه أو من شجرة المقررات.' : 'No desired courses yet. Add courses from the catalog below or the course tree.'}</p><Link to="/workspace/tree">{ar ? 'فتح شجرة المقررات' : 'Open course tree'}</Link></div> : <ul className={styles.selectedList}>{selection.desired.map((id) => <li key={id}><CourseIdentity course={courseById.get(id)} id={id} locale={locale}/><button type="button" onClick={() => toggleDesired(id)}>{ar ? 'إزالة' : 'Remove'}</button></li>)}</ul>}
        <div className={styles.panelFooter}><Link to="/workspace/completed">{ar ? `المقررات المكتملة (${selection.completed.length})` : `Completed courses (${selection.completed.length})`}</Link></div>
      </section>

      <section className={styles.panel} aria-labelledby="catalog-title">
        <div className={styles.panelHead}><div><h2 id="catalog-title">{ar ? 'إضافة من الفهرس' : 'Add from catalog'}</h2><p>{ar ? 'اختيار المقرر لا يعني أنك مؤهل له.' : 'Choosing a course does not establish eligibility.'}</p></div></div>
        <div className={styles.filters}><label>{ar ? 'بحث' : 'Search'}<input value={query} onChange={(event) => setQuery(event.target.value)} placeholder={ar ? 'اسم المقرر أو رقمه' : 'Course name or ID'} /></label><label>{ar ? 'الفئة' : 'Category'}<select value={category} onChange={(event) => setCategory(event.target.value)}><option value="all">{ar ? 'كل الفئات' : 'All categories'}</option>{categories.map((item) => <option key={item} value={item}>{item}</option>)}</select></label></div>
        {catalogLoading && <p className={styles.state} role="status">{ar ? 'جارٍ تحميل الفهرس…' : 'Loading catalog…'}</p>}
        {catalogError && <div className={styles.state} role="alert"><p>{catalogError}</p><Button variant="secondary" onClick={() => void reloadCatalog()}>{ar ? 'إعادة المحاولة' : 'Retry'}</Button></div>}
        {!catalogLoading && !catalogError && !catalog && <p className={styles.state}>{ar ? 'الفهرس غير متاح.' : 'Catalog unavailable.'}</p>}
        {catalog && !catalogLoading && <div className={styles.catalogList}>{matches.length === 0 ? <p className={styles.state}>{ar ? 'لا توجد مقررات مطابقة.' : 'No matching courses.'}</p> : matches.map((course) => <div className={styles.catalogRow} key={course.course_id}><CourseIdentity course={course} id={course.course_id} locale={locale}/><button type="button" aria-pressed={selection.desired.includes(course.course_id)} disabled={selection.completed.includes(course.course_id)} onClick={() => toggleDesired(course.course_id)}>{selection.completed.includes(course.course_id) ? (ar ? 'مكتمل' : 'Completed') : selection.desired.includes(course.course_id) ? (ar ? 'إزالة' : 'Remove') : (ar ? 'إضافة' : 'Add')}</button></div>)}</div>}
      </section>
    </div>

    <section className={styles.panel} aria-labelledby="facts-title">
      <div className={styles.panelHead}><div><h2 id="facts-title">{ar ? 'معلومات أكاديمية اختيارية' : 'Optional academic facts'}</h2><p>{ar ? 'أدخل معلوماتك المؤكدة فقط. ترك الحقل فارغًا يعني أن المعلومة غير معروفة.' : 'Enter only facts you know. A blank field means the fact is unknown.'}</p></div><button type="button" className={styles.clear} onClick={() => setAcademicContext(null)}>{ar ? 'مسح المعلومات' : 'Clear facts'}</button></div>
      <div className={styles.factGrid}>
        <label>{ar ? 'الساعات المكتملة والناجحة' : 'Completed and passed credit hours'}<input type="number" min="0" max="300" step="1" value={context.completed_passed_credit_hours ?? ''} onChange={(event) => { const value = event.target.value; if (value === '' || (/^\d+$/.test(value) && Number(value) <= 300)) updateContext({ completed_passed_credit_hours: value === '' ? undefined : Number(value) }); }} /></label>
        <label>{ar ? 'هل هذا فصلك الأخير؟' : 'Is this your final semester?'}<select value={context.is_final_semester ?? 'unknown'} onChange={(event) => updateContext({ is_final_semester: event.target.value as 'yes' | 'no' | 'unknown' })}><option value="unknown">{ar ? 'غير معروف' : 'Unknown'}</option><option value="yes">{ar ? 'نعم' : 'Yes'}</option><option value="no">{ar ? 'لا' : 'No'}</option></select></label>
      </div>
      {selection.desired.length > 0 && <fieldset className={styles.factGroup}><legend>{ar ? 'موافقات القسم للمقررات المرغوبة' : 'Department approval for desired courses'}</legend><div className={styles.approvals}>{selection.desired.map((id) => <label key={id}><span><bdi dir="ltr">{id}</bdi> · {courseById.has(id) ? courseName(courseById.get(id)!, locale) : (ar ? 'مقرر غير معروف' : 'Unknown course')}</span><select value={context.department_approvals?.[id] ?? 'unknown'} onChange={(event) => updateContext({ department_approvals: { ...context.department_approvals, [id]: event.target.value as 'yes' | 'no' | 'unknown' } })}><option value="unknown">{ar ? 'غير معروف' : 'Unknown'}</option><option value="yes">{ar ? 'تمت الموافقة' : 'Approved'}</option><option value="no">{ar ? 'لم تتم الموافقة' : 'Not approved'}</option></select></label>)}</div></fieldset>}
      <fieldset className={styles.factGroup}><legend>{ar ? 'علامات امتحانات المستوى' : 'Placement exam scores'}</legend><div className={styles.factGrid}>{EXAMS.map((exam) => <label key={exam}>{exam === 'computer' ? (ar ? 'الحاسوب' : 'Computer') : exam === 'arabic' ? (ar ? 'العربية' : 'Arabic') : (ar ? 'الإنجليزية' : 'English')}<input type="number" min="0" max="100" step="1" value={context.placement_exam_scores?.[exam] ?? ''} onChange={(event) => { const value = event.target.value; if (value === '' || (/^\d+$/.test(value) && Number(value) <= 100)) updateContext({ placement_exam_scores: { ...context.placement_exam_scores, [exam]: value === '' ? null : Number(value) } }); }} /></label>)}</div></fieldset>
      {catalog && <fieldset className={styles.factGroup}><legend>{ar ? 'إعفاءات المقررات الموثقة لديك' : 'Your documented course exemptions'}</legend><p>{ar ? 'الإعفاء مختلف عن إنهاء المقرر، وقد يحتاج الفحص إلى مراجعة إن تعارض مع علامات المستوى.' : 'An exemption differs from completing a course. Conflicting placement scores may require review.'}</p><div className={styles.exemptionInput}><select aria-label={ar ? 'مقرر معفى' : 'Exempted course'} value={exemptionId} onChange={(event) => setExemptionId(event.target.value)}><option value="">{ar ? 'اختر مقررًا' : 'Choose a course'}</option>{courses.filter((course) => !exempted.includes(course.course_id)).map((course) => <option key={course.course_id} value={course.course_id}>{course.course_id} · {courseName(course, locale)}</option>)}</select><Button type="button" variant="secondary" disabled={!exemptionId} onClick={addExemption}>{ar ? 'إضافة إعفاء' : 'Add exemption'}</Button></div>{exempted.length > 0 && <ul className={styles.exemptions}>{exempted.map((id) => <li key={id}><bdi dir="ltr">{id}</bdi><button type="button" onClick={() => updateContext({ exempted_course_ids: exempted.filter((item) => item !== id) })}>{ar ? 'إزالة' : 'Remove'}</button></li>)}</ul>}</fieldset>}
    </section>

    <div className={styles.actionBar}><div><strong>{ar ? `${selection.desired.length} مقرر للفحص` : `${selection.desired.length} courses to check`}</strong><span>{ar ? 'يحدد الـCore الحالة بعد إرسال طلبك.' : 'The Core determines each status after your request.'}</span></div><Button type="button" onClick={() => void runCheck()} disabled={selection.desired.length === 0 || eligibilityLoading}>{eligibilityLoading ? (ar ? 'جارٍ الفحص…' : 'Checking…') : (ar ? 'فحص الأهلية' : 'Check eligibility')}</Button></div>
    {eligibilityError && <p className={styles.error} role="alert">{eligibilityError}</p>}
  </article>;
}

function CourseIdentity({ course, id, locale }: { course?: CatalogCourse; id: string; locale: Locale }) {
  return <div className={styles.courseIdentity}><bdi dir="ltr">{id}</bdi><strong lang={locale === 'ar' || !course?.name_en ? 'ar' : 'en'}>{course ? courseName(course, locale) : (locale === 'ar' ? 'غير موجود في الفهرس الحالي' : 'Not in the current catalog')}</strong></div>;
}
