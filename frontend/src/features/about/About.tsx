import { useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAppState } from '../../app/state/useAppState';
import { Icon } from '../../components/ui/Icon';
import { StatusBadge } from '../../components/ui/StatusBadge';
import styles from './About.module.css';

export function About() {
  const { locale } = useAppState();
  const ar=locale==='ar';
  const labels=ar?['الفهرس الذي نستخدمه','ماذا تعني النتيجة','ما لا يتم التحقق منه','البيانات والخصوصية']:['Catalog scope','What a result means','What is not checked','Data and privacy'];
  useEffect(() => {
    document.title = `${ar ? 'حول الأداة وحدودها' : 'About & limitations'} · RegisterGuard`;
    document.querySelectorAll('.about-content section').forEach((section,index)=>{section.id=`section-${index+1}`;});
  }, [ar]);
  return <article className={styles.page}>
    <div className={styles.breadcrumb}>{ar?'مساحة العمل':'WORKSPACE'} <span>/</span> {ar?'حول الأداة':'ABOUT'}</div>
    <header className={styles.header}><p className={styles.kicker}>{ar?'النطاق والثقة':'SCOPE & TRUST'}</p><h1>{ar?'حول الأداة وحدودها':'About & limitations'}</h1><p>{ar?'مساعد تخطيط يستخدم فهرس المقررات التجريبي المراجع للمشروع.':'A planning aid connected to the project-reviewed pilot course catalog.'}</p></header>
    <aside className={styles.notice}><Icon name="info"/><div><strong>{ar?'للإرشاد فقط':'Advisory only'}</strong><p>{ar?'الفهرس قاعدة مشروع مراجعة، وليس سياسة تسجيل رسمية معتمدة من الجامعة.':'The catalog is project-reviewed. It is not independently certified university registration policy.'}</p></div></aside>
    <div className={styles.layout}><div className={`${styles.sections} about-content`}>
      <section><span>01</span><div><h2>{labels[0]}</h2><p>{ar?'يقرأ RegisterGuard بيانات الخطة من ملفات المشروع ويتحقق من بنيتها عند التحميل. أسماء المقررات في المصدر باللغة العربية.':'RegisterGuard loads the study plan from project catalog files and validates their structure. Course names in the source are Arabic.'}</p></div></section>
      <section><span>02</span><div><h2>{labels[1]}</h2><p>{ar?'يعرض التطبيق حالة محسوبة من Core الحتمي. المتصفح لا يقرر الأهلية. المعلومات الناقصة أو الغامضة تبقى بحاجة إلى مراجعة.':'The app displays a result calculated by the deterministic Core. The browser does not decide eligibility. Missing or ambiguous information stays under review.'}</p><div className={styles.statuses}>{(['eligible','ineligible','already_completed','needs_review'] as const).map(status=><div key={status}><StatusBadge status={status} locale={locale}/><p>{statusDescription(status,locale)}</p></div>)}</div></div></section>
      <section><span>03</span><div><h2>{labels[2]}</h2><ul>{(ar?['توفر المقاعد والشعب','تعارضات الجدول أو ملاءمته','قرار التسجيل الرسمي','حساب الطالب أو سجلاته الجامعية']:['Seat or section availability','Timetable fit or schedule conflicts','Official enrollment decisions','University student accounts or records']).map(text=><li key={text}>{text}</li>)}</ul></div></section>
      <section><span>04</span><div><h2>{labels[3]}</h2><p>{ar?'لا يتصل التطبيق بنظام سجلات الجامعة ولا يسترجع سجل طالب. تُرسل المعلومات التي يدخلها المستخدم إلى خدمة المشروع فقط عند طلب الفحص، ولا تحفظها هذه الخدمة.':'The app does not connect to a university student-record system or retrieve a student record. User-entered facts are sent to the project service only when a check is requested; the service does not persist them.'}</p></div></section>
    </div><nav className={styles.onPage} aria-label={ar?'في هذه الصفحة':'On this page'}><strong>{ar?'في هذه الصفحة':'ON THIS PAGE'}</strong>{labels.map((label,index)=><a href={`#section-${index+1}`} key={label}>{label}</a>)}</nav></div>
    <Link className={styles.back} to="/workspace">{ar?'العودة إلى مساحة التخطيط':'Return to workspace'} <Icon name="arrow"/></Link>
  </article>;
}

function statusDescription(status:'eligible'|'ineligible'|'already_completed'|'needs_review',locale:'en'|'ar') {
  const text={
    en:{eligible:'Available reviewed rules are satisfied; this is not a registration decision.',ineligible:'A displayed prerequisite or condition is unmet.',already_completed:'The supplied information marks this course completed.',needs_review:'A rule or fact is incomplete, unknown or ambiguous.'},
    ar:{eligible:'تحققت القواعد المتاحة المراجعة؛ وهذا ليس قرار تسجيل.',ineligible:'يوجد متطلب سابق أو شرط ظاهر غير مستوفى.',already_completed:'تُظهر المعلومات المقدمة أن المقرر مكتمل.',needs_review:'القاعدة أو المعلومة ناقصة أو غير معروفة أو ملتبسة.'},
  };
  return text[locale][status];
}
