import { Link } from 'react-router-dom';
import { useAppState } from '../../app/state/AppState';
import { demoData } from '../../lib/fixtures/demo';
import { Button } from '../../components/ui/Button';
import { Icon } from '../../components/ui/Icon';
import styles from './Overview.module.css';

export function Overview() {
  const { locale, selection, toggleDesired } = useAppState();
  const ar = locale === 'ar';
  const completed = demoData.courses.find(course => selection.completed.includes(course.course_id));
  const desired = demoData.courses.find(course => selection.desired.includes(course.course_id));
  return <div className={styles.page}>
    <div className={styles.breadcrumb}>{ar?'مساحة العمل':'WORKSPACE'} <span>/</span> {ar?'نظرة عامة':'OVERVIEW'}</div>
    <div className={styles.heading}><div><p className={styles.kicker}>{ar?'تخطيطك الأكاديمي':'YOUR PLANNING DESK'}</p><h1>{ar?'مساحة التخطيط':'Planning workspace'}</h1><p className={styles.intro}>{ar?'راجع مسار المقررات قبل أن تختار ما تريد التحقق منه.':'Review the course path before choosing what to check.'}</p></div><Link to="/workspace/tree"><Button>{ar?'استكشف شجرة المقررات':'Explore course tree'} <Icon name="arrow"/></Button></Link></div>
    <div className={styles.demoNotice}><span>DEMO</span>{ar?'أسماء المقررات والاختيارات وروابط المتطلبات بيانات اصطناعية لمراجعة التصميم.':'Synthetic course names, selections and prerequisite links for design review.'}</div>
    <section className={styles.pathPanel} aria-labelledby="path-title">
      <div className={styles.panelHeading}><div><p className={styles.kicker}>{ar?'مسار المقررات':'COURSE PATH'}</p><h2 id="path-title">{ar?'اعرف ما يسبق المقرر':'Understand what comes first'}</h2><p>{ar?'مسار تجريبي صغير يوضح طريقة قراءة المتطلبات السابقة.':'A small DEMO path shows how prerequisite links are read.'}</p></div><Link to="/workspace/tree" className={styles.textLink}>{ar?'عرض الشجرة الكاملة':'Open full tree'} <Icon name="arrow"/></Link></div>
      <ol className={styles.path} aria-label={ar?'مسار مقررات تجريبي':'Synthetic course path'}>
        {demoData.courses.slice(0,3).map((course,index)=><li key={course.course_id} className={styles.pathNode}><span className={styles.step}>{String(index+1).padStart(2,'0')}</span><span className={`${styles.node} ${index===0?styles.completed:index===2?styles.selected:''}`} aria-hidden="true">{index===0?<Icon name="check"/>:null}</span><strong>{course.name[locale]}</strong><bdi dir="ltr">{course.course_id}</bdi><small>{index===0?(ar?'محدد كمكتمل':'Selected as completed'):index===1?(ar?'خطوة متطلب سابقة':'Prerequisite step'):(ar?'محدد كمرغوب':'Selected as desired')}</small></li>)}
      </ol>
      <div className={styles.pathFooter}><span>{ar?'تظهر الشجرة التفاعلية الكاملة في شاشة شجرة المقررات.':'The full interactive tree lives in Course Tree.'}</span><Link to="/workspace/tree">{ar?'افتح الشجرة':'Open tree'} <Icon name="arrow"/></Link></div>
    </section>
    <section className={styles.selectionPanel} aria-labelledby="selection-title">
      <div className={styles.selectionHeading}><div><p className={styles.kicker}>{ar?'اختياراتك الحالية':'CURRENT SELECTIONS'}</p><h2 id="selection-title">{ar?'مقرراتك':'Your courses'}</h2></div><Link to="/workspace/planner">{ar?'تعديل المقررات':'Edit courses'}</Link></div>
      <div className={styles.groups}><div><div className={styles.groupTitle}><h3>{ar?'مكتملة':'Completed'}</h3><span>{ar?'حسب إدخالك':'Declared by you'}</span></div>{completed&&<CourseRow name={completed.name[locale]} id={completed.course_id} icon="check"/>}</div><div><div className={styles.groupTitle}><h3>{ar?'مرغوبة':'Desired'}</h3><span>{ar?'للتحقق لاحقًا':'To check later'}</span></div>{desired&&<CourseRow name={desired.name[locale]} id={desired.course_id} icon="tree"/>}{!desired&&<p className={styles.empty}>{ar?'لم تختر مقررًا بعد.':'No desired course selected.'}</p>}</div></div>
      <div className={styles.checkState}><Icon name="info"/><span>{ar?'لم يُجرَ فحص أهلية في هذه الجلسة التجريبية.':'No eligibility check has run in this DEMO session.'}</span><button type="button" onClick={()=>toggleDesired('0002001')}>{desired?(ar?'إزالة المقرر المرغوب':'Remove desired course'):(ar?'إضافة مقرر تجريبي':'Add a DEMO course')}</button></div>
    </section>
    <aside className={styles.advisory}><Icon name="info"/><span>{ar?'للإرشاد فقط. لا يتحقق RegisterGuard من المقاعد أو ملاءمة الجدول أو التسجيل الرسمي.':'Advisory only. RegisterGuard does not verify seats, timetable fit or official registration.'}</span><Link to="/about">{ar?'اقرأ الحدود':'Read limitations'}</Link></aside>
  </div>;
}
function CourseRow({name,id,icon}:{name:string;id:string;icon:'check'|'tree'}) { return <div className={styles.courseRow}><span><Icon name={icon}/></span><div><strong>{name}</strong><bdi dir="ltr">{id}</bdi></div></div>; }
