import { useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAppState } from '../../app/state/AppState';
import { Icon } from '../../components/ui/Icon';
import { StatusBadge } from '../../components/ui/StatusBadge';
import styles from './About.module.css';

export function About() {
  const { locale } = useAppState();
  const ar=locale==='ar';
  useEffect(() => {
    document.title = `${ar ? 'حول الأداة وحدودها' : 'About & limitations'} · RegisterGuard`;
    document.querySelectorAll('.about-content section').forEach((section, index) => { section.id = `section-${index + 1}`; });
  }, [ar]);
  const labels=ar?['ما يغطيه هذا الإصدار التجريبي','ماذا تعني النتيجة','ما لا يتم التحقق منه','البيانات والخصوصية']:['What this pilot covers','What a result means','What is not checked','Data and privacy'];
  return <article className={styles.page}>
    <div className={styles.breadcrumb}>{ar?'مساحة العمل':'WORKSPACE'} <span>/</span> {ar?'حول الأداة':'ABOUT'}</div>
    <header className={styles.header}><p className={styles.kicker}>{ar?'النطاق والثقة':'SCOPE & TRUST'}</p><h1>{ar?'حول الأداة وحدودها':'About & limitations'}</h1><p>{ar?'أداة تخطيط لفهرس تجريبي محدود. افهم حدودها قبل الاعتماد على أي نتيجة.':'A planning aid for a limited pilot catalog. Understand the boundaries before relying on any result.'}</p></header>
    <aside className={styles.notice}><Icon name="info"/><div><strong>{ar?'للإرشاد فقط':'Advisory only'}</strong><p>{ar?'لا يقرر RegisterGuard التسجيل الرسمي ولا يتحقق من المقاعد أو ملاءمة الجدول.':'RegisterGuard does not make official enrollment decisions or verify seats or timetable fit.'}</p></div></aside>
    <div className={styles.layout}><div className={`${styles.sections} about-content`}>
      <section><span>01</span><div><h2>{labels[0]}</h2><p>{ar?'يستكشف RegisterGuard فهرسًا تجريبيًا محدودًا لتخصص الذكاء الاصطناعي. بيانات التصميم وأسماء المقررات والروابط هنا اصطناعية وليست سياسة جامعية معتمدة.':'RegisterGuard explores a limited AI-specialization pilot catalog. Design data, course names and prerequisite links shown here are synthetic and are not verified university policy.'}</p></div></section>
      <section><span>02</span><div><h2>{labels[1]}</h2><p>{ar?'تعرض الواجهة حالة مقدمة من مصدر القواعد. لا تحسب الواجهة الأهلية. المعلومات الناقصة أو الغامضة تحتاج إلى مراجعة.':'The interface displays a status supplied by the rules source. The browser does not calculate eligibility. Missing or ambiguous information needs review.'}</p><div className={styles.statuses}>{(['eligible','ineligible','already_completed','needs_review'] as const).map(status=><div key={status}><StatusBadge status={status} locale={locale}/><p>{statusDescription(status,locale)}</p></div>)}</div></div></section>
      <section><span>03</span><div><h2>{labels[2]}</h2><ul>{(ar?['توفر المقاعد والشعب','تعارضات الجدول أو ملاءمته','قرارات التسجيل الرسمية','السجلات الطلابية الحقيقية في العرض التجريبي']:['Seat or section availability','Timetable fit or schedule conflicts','Official enrollment decisions','Real student records in this DEMO']).map(text=><li key={text}>{text}</li>)}</ul></div></section>
      <section><span>04</span><div><h2>{labels[3]}</h2><p>{ar?'يستخدم هذا العرض بيانات اصطناعية فقط. تبقى اختيارات المقررات في ذاكرة الصفحة ولا تُرسل إلى خدمة.':'This preview uses synthetic data only. Course selections remain in page memory and are not sent to a service.'}</p></div></section>
    </div><nav className={styles.onPage} aria-label={ar?'في هذه الصفحة':'On this page'}><strong>{ar?'في هذه الصفحة':'ON THIS PAGE'}</strong>{labels.map((label,index)=><a href={`#section-${index+1}`} key={label}>{label}</a>)}</nav></div>
    <Link className={styles.back} to="/workspace">{ar?'العودة إلى مساحة التخطيط':'Return to workspace'} <Icon name="arrow"/></Link>
  </article>;
}
function statusDescription(status:'eligible'|'ineligible'|'already_completed'|'needs_review',locale:'en'|'ar') { const text={en:{eligible:'May proceed to review under available rules; no registration decision.',ineligible:'A displayed prerequisite or condition is unmet.',already_completed:'The supplied information marks this course completed.',needs_review:'A rule or fact is incomplete, unknown or ambiguous.'},ar:{eligible:'قد ينتقل للمراجعة وفق القواعد المتاحة؛ لا يعني قرار تسجيل.',ineligible:'يوجد متطلب سابق أو شرط ظاهر غير مستوفى.',already_completed:'تُظهر المعلومات المقدمة أن المقرر مكتمل.',needs_review:'القاعدة أو المعلومة ناقصة أو غير معروفة أو ملتبسة.'}};return text[locale][status];}
