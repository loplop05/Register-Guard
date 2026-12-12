import { Link } from 'react-router-dom';
import { useAppState } from '../../app/state/useAppState';
import { Button } from '../../components/ui/Button';
import { Icon } from '../../components/ui/Icon';
import styles from './Overview.module.css';

export function Overview() {
  const { locale, selection, catalog, catalogError, catalogLoading, reloadCatalog } = useAppState();
  const ar = locale === 'ar';
  const courses = catalog?.courses ?? [];
  const advisoryNotice = catalog?.advisory_notice;
  const displayedNotice = ar && advisoryNotice === 'Advisory only. This project-reviewed pilot catalog is not official registration policy and does not check seats or timetable fit.'
    ? 'للإرشاد فقط. فهرس المشروع التجريبي المراجع ليس سياسة تسجيل رسمية، ولا يتحقق من توفر المقاعد أو ملاءمة الجدول.'
    : advisoryNotice ?? (ar ? 'الفهرس الأكاديمي قيد التحميل.' : 'Loading the academic catalog.');
  return <div className={styles.page}>
    <div className={styles.breadcrumb}>{ar?'مساحة العمل':'WORKSPACE'} <span>/</span> {ar?'نظرة عامة':'OVERVIEW'}</div>
    <div className={styles.heading}><div><p className={styles.kicker}>{ar?'تخطيطك الأكاديمي':'ACADEMIC PLANNING'}</p><h1>{ar?'مساحة التخطيط':'Planning workspace'}</h1><p className={styles.intro}>{ar?'استكشف مقررات الخطة ثم اختر ما تريد مراجعته.':'Explore the study plan, then choose courses to review.'}</p></div><Link to="/workspace/tree"><Button>{ar?'استكشف شجرة المقررات':'Explore course tree'} <Icon name="arrow"/></Button></Link></div>
    <div className={styles.notice}><Icon name="info"/><span>{displayedNotice}</span></div>
    <section className={styles.catalogPanel} aria-labelledby="catalog-title">
      <div className={styles.panelHeading}><div><p className={styles.kicker}>{ar?'فهرس الخطة':'STUDY PLAN CATALOG'}</p><h2 id="catalog-title">{ar?'المقررات المتاحة في الفهرس':'Courses in the catalog'}</h2><p>{ar?'الأسماء أدناه من الخطة التجريبية المراجعة للمشروع.':'Course records are loaded from the project-reviewed pilot catalog.'}</p></div><span className={styles.count}>{catalogLoading?'…':catalogError?'—':catalog?.catalog_count ?? 0}<small>{ar?'مقررًا':'courses'}</small></span></div>
      {catalogLoading&&<div className={styles.state} role="status">{ar?'جارٍ تحميل الفهرس…':'Loading the catalog…'}</div>}
      {catalogError&&<div className={styles.error} role="alert"><strong>{ar?'تعذر تحميل فهرس المقررات':'Could not load the course catalog'}</strong><p>{catalogError}</p><button onClick={()=>void reloadCatalog()}>{ar?'إعادة المحاولة':'Retry'}</button></div>}
      {catalog&&!catalogLoading&&<div className={styles.courseList}>
        {courses.slice(0,6).map(course=><div className={styles.courseRow} key={course.course_id}><span className={styles.courseMark}><Icon name="book"/></span><div className={styles.courseCopy}><strong lang={ar || !course.name_en ? 'ar' : 'en'} dir={ar || !course.name_en ? 'rtl' : 'ltr'}>{ar ? course.name_ar : (course.name_en || course.name_ar)}</strong><div><bdi dir="ltr">{course.course_id}</bdi><span>{course.credits===null?(ar?'الساعات غير محددة':'Credits unavailable'):`${course.credits} ${ar?'ساعات':'credits'}`}</span><span className={course.prerequisite_coverage_complete?styles.reviewed:styles.needsReview}>{course.prerequisite_coverage_complete?(ar?'تغطية المتطلبات مكتملة':'Prerequisite coverage reviewed'):(ar?'تغطية المتطلبات تحتاج مراجعة':'Prerequisite coverage needs review')}</span></div></div><span className={styles.courseArrow} aria-hidden="true">{course.prerequisite_ids.length?course.prerequisite_ids.length:0}</span></div>)}
      </div>}
      {catalog&&<div className={styles.panelFooter}><span>{ar?'عدد العلاقات المسجلة في الفهرس: ':'Recorded prerequisite links: '}{courses.reduce((sum,course)=>sum+course.prerequisite_ids.length,0)}</span><Link to="/workspace/tree">{ar?'عرض المقررات والعلاقات':'Open course tree'} <Icon name="arrow"/></Link></div>}
    </section>
    <section className={styles.selectionPanel} aria-labelledby="selection-title"><div><p className={styles.kicker}>{ar?'اختياراتك':'YOUR PLAN'}</p><h2 id="selection-title">{ar?'مقرراتك':'Your courses'}</h2></div>{selection.completed.length===0&&selection.desired.length===0?<p className={styles.empty}>{ar?'لم تضف مقررات إلى خطتك بعد. ابدأ من شجرة المقررات أو المخطط.':'You have not added courses to your plan yet. Start from Course Tree or Planner.'}</p>:<div className={styles.selectionCounts}><span>{ar?'مكتملة':'Completed'} · {selection.completed.length}</span><span>{ar?'مرغوبة':'Desired'} · {selection.desired.length}</span></div>}<div className={styles.selectionLinks}><Link to="/workspace/completed">{ar?'المقررات المكتملة':'Completed courses'}</Link><Link to="/workspace/planner">{ar?'مخطط المقررات':'Course planner'}</Link></div></section>
    <aside className={styles.advisory}><Icon name="info"/><span>{ar?'النتائج استشارية وتعتمد على بيانات القواعد المتاحة. لا يتم التحقق من المقاعد أو الجدول أو التسجيل الرسمي.':'Results are advisory and depend on available rule data. Seat availability, timetable fit, and official registration are not checked.'}</span><Link to="/about">{ar?'حدود الأداة':'About & limitations'}</Link></aside>
  </div>;
}
