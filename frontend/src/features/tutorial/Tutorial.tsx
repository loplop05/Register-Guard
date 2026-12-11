import { useRef, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAppState } from '../../app/state/useAppState';
import { Button } from '../../components/ui/Button';
import styles from './Tutorial.module.css';

type Step = [string, string, string[]];
type TutorialCopy = { title: string; intro: string; step: string; of: string; back: string; next: string; finish: string; skip: string; restart: string; done: string; continue: string; example: string; help: string; steps: Step[] };
const copy: Record<'en' | 'ar', TutorialCopy> = {
  en: { title: 'Learn to plan your semester', intro: 'An optional four-step guide. Your actual course selections will not change.', step: 'Step', of: 'of', back: 'Back', next: 'Next', finish: 'Finish', skip: 'Skip tutorial', restart: 'Restart tutorial', done: 'You are ready to start planning.', continue: 'Continue to workspace', example: 'Instructional example — not an eligibility result', help: 'Help & limitations', steps: [ ['Explore the course tree', 'Follow the course connections to understand how your study plan is organized.', ['Study plan', 'Course connections', 'Course details']], ['Mark completed courses', 'Select only courses you have successfully completed. You can change your choices later.', ['Completed course', 'Select completed', 'Review selection']], ['Choose desired courses', 'Add the courses you want to study next. Selection is not registration or eligibility.', ['Desired course', 'Add to planner', 'Review choices']], ['Review your results', 'Run the eligibility check in the planner and read the reasons and missing requirements.', ['Run check', 'Read reasons', 'Refine your plan']] ] },
  ar: { title: 'تعلّم التخطيط لفصلك الدراسي', intro: 'دليل اختياري من أربع خطوات. لن تتغير اختيارات مقرراتك الفعلية.', step: 'الخطوة', of: 'من', back: 'السابق', next: 'التالي', finish: 'إنهاء', skip: 'تخطي الدليل', restart: 'إعادة الدليل', done: 'أنت جاهز لبدء التخطيط.', continue: 'انتقل إلى مساحة العمل', example: 'مثال تعليمي — ليس نتيجة أهلية', help: 'المساعدة وحدود الأداة', steps: [ ['استكشف شجرة المقررات', 'تابع الروابط بين المقررات لفهم تنظيم خطتك الدراسية.', ['الخطة الدراسية', 'روابط المقررات', 'تفاصيل المقرر']], ['حدد المقررات المكتملة', 'اختر المقررات التي أنهيتها بنجاح فقط. يمكنك تعديل اختياراتك لاحقًا.', ['مقرر مكتمل', 'تحديد المكتمل', 'مراجعة الاختيارات']], ['اختر المقررات المطلوبة', 'أضف المقررات التي ترغب بدراستها لاحقًا. الاختيار لا يعني الأهلية أو التسجيل.', ['مقرر مطلوب', 'إضافة للمخطط', 'مراجعة الاختيارات']], ['راجع النتائج', 'نفّذ فحص الأهلية في المخطط واقرأ الأسباب والمتطلبات الناقصة.', ['تنفيذ الفحص', 'قراءة الأسباب', 'تعديل الخطة']] ] },
};

// Only tutorial progress is retained while this module is loaded; never student selections.
let progress = { index: 0, finished: false };
export function Tutorial() {
  const { locale } = useAppState();
  const navigate = useNavigate();
  const t = copy[locale];
  const [state, setState] = useState(() => ({ ...progress }));
  const heading = useRef<HTMLHeadingElement>(null);
  const [practice, setPractice] = useState<number | null>(null);
  function change(index: number, finished = false) {
    setPractice(null);
    progress = { index, finished };
    setState(progress);
    requestAnimationFrame(() => heading.current?.focus());
  }
  const [title, detail, labels] = t.steps[state.index];
  return <div className={styles.page} lang={locale} dir={locale === 'ar' ? 'rtl' : 'ltr'}>
    <header><h1>{t.title}</h1><p>{t.intro}</p><Button variant="quiet" onClick={() => navigate('/workspace')}>{t.skip}</Button></header>
    <ol className={styles.progress} aria-label={t.title}>{t.steps.map(([label], i) => <li key={i} aria-current={!state.finished && i === state.index ? 'step' : undefined} className={i <= state.index ? styles.active : ''}><span>{i + 1}</span><span>{label}</span></li>)}</ol>
    <section className={styles.lesson}>
      <div><p role="status" className={styles.count}>{t.step} {state.index + 1} {t.of} 4</p><h2 ref={heading} tabIndex={-1}>{state.finished ? t.done : title}</h2>{!state.finished && <p>{detail}</p>}
        <div className={styles.actions}>{state.finished ? <Button onClick={() => navigate('/workspace')}>{t.continue}</Button> : <><Button variant="secondary" disabled={state.index === 0} onClick={() => change(state.index - 1)}>{t.back}</Button><Button onClick={() => state.index === 3 ? change(3, true) : change(state.index + 1)}>{state.index === 3 ? t.finish : t.next}</Button></>}<Button variant="quiet" onClick={() => change(0)}>{t.restart}</Button></div>
      </div>
      {!state.finished && <figure className={styles.example}><figcaption>{t.example}</figcaption><div className={styles.practiceHint}>{locale === 'ar' ? 'جرّب اختيار عنصر في المثال فقط.' : 'Try selecting an item in this example only.'}</div><ol data-step={state.index}>{labels.map((label, i) => <li key={label}><button type="button" aria-pressed={practice === i} onClick={() => setPractice(practice === i ? null : i)}><span className={styles.practiceMark} aria-hidden="true">{practice === i ? '✓' : state.index === 0 ? '○' : state.index === 1 ? '□' : state.index === 2 ? '+' : '→'}</span>{label}</button></li>)}</ol><p className={styles.practiceFeedback} role="status">{practice !== null ? (locale === 'ar' ? 'تم اختيار عنصر للتدريب فقط.' : 'Example selected — practice only.') : ''}</p></figure>}
    </section>
    <Link className={styles.help} to="/about">{t.help}</Link>
  </div>;
}
