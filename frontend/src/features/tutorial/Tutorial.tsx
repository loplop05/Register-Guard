import { useRef, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAppState } from '../../app/state/useAppState';
import { Button } from '../../components/ui/Button';
import { Icon } from '../../components/ui/Icon';
import styles from './Tutorial.module.css';

type TutorialStep = {
  title: string;
  description: string;
  href: string;
  link: string;
  practice: string[];
  note?: string;
};

type TutorialCopy = {
  title: string;
  intro: string;
  progress: string;
  step: string;
  of: string;
  back: string;
  next: string;
  finish: string;
  skip: string;
  restart: string;
  done: string;
  doneDetail: string;
  continue: string;
  example: string;
  practiceHint: string;
  practiceFeedback: string;
  help: string;
  steps: TutorialStep[];
};

const copy: Record<'en' | 'ar', TutorialCopy> = {
  en: {
    title: 'Learn to plan your semester',
    intro: 'A short, optional guide to the RegisterGuard workspace. Your academic selections stay as they are.',
    progress: 'Tutorial progress',
    step: 'Step',
    of: 'of',
    back: 'Back',
    next: 'Next',
    finish: 'Finish tutorial',
    skip: 'Skip to workspace',
    restart: 'Restart tutorial',
    done: 'You are ready to start planning.',
    doneDetail: 'Your tutorial choices were only practice. Open the workspace whenever you are ready.',
    continue: 'Open workspace',
    example: 'Practice preview · not student data or an eligibility result',
    practiceHint: 'Select a tile to highlight it. This practice does not change your plan or send a request.',
    practiceFeedback: 'Practice item highlighted. Your workspace selections are unchanged.',
    help: 'Help and limitations',
    steps: [
      { title: 'Explore the course tree', description: 'Browse the supported study plan and follow reviewed prerequisite relationships to understand how courses connect.', href: '/workspace/tree', link: 'Open the course tree', practice: ['Curriculum overview', 'Course details', 'Prerequisite path'] },
      { title: 'Mark completed courses', description: 'In the workspace, mark only the courses you have successfully completed. You can review and change these choices later.', href: '/workspace/completed', link: 'Open completed courses', practice: ['Completed course', 'Review selections', 'Change a selection'] },
      { title: 'Build a semester plan', description: 'Add courses you want to consider for a future semester. Choosing a course is not an eligibility decision or university registration.', href: '/workspace/planner', link: 'Open the semester planner', practice: ['Course to consider', 'Review plan', 'Academic context'] },
      { title: 'Run and understand the check', description: 'Request an eligibility check from the planner. Read the Core status and its reasons; the browser and Advisor do not decide eligibility.', href: '/workspace/planner', link: 'Open the planner', practice: ['Run the Core check', 'Read the reason', 'Review requirements'] },
      { title: 'Understand the AI Advisor', description: 'The Advisor can explain reviewed catalog information and check your shared plan against Core. Share your plan only when you want personalized guidance.', href: '/workspace/advisor', link: 'View the Advisor area', practice: ['Ask for an explanation', 'Check approved information', 'Compare with the Core result'], note: 'Messaging requires an enabled service and authorized access. Academic answers and citations follow their separate review and release permissions. The Advisor cannot override Core results.' },
      { title: 'Finish and enter the workspace', description: 'You can return to this guide whenever you need it. Your real course choices are made in the workspace and remain under your control.', href: '/workspace', link: 'Preview the workspace link', practice: ['Explore when ready', 'Return to this guide', 'Read scope and limitations'] },
    ],
  },
  ar: {
    title: 'تعلّم التخطيط لفصلك الدراسي',
    intro: 'دليل قصير واختياري للتعرّف إلى مساحة عمل RegisterGuard. تبقى اختياراتك الأكاديمية كما هي.',
    progress: 'تقدّم الدليل',
    step: 'الخطوة',
    of: 'من',
    back: 'السابق',
    next: 'التالي',
    finish: 'إنهاء الدليل',
    skip: 'تخطّي إلى مساحة العمل',
    restart: 'إعادة الدليل',
    done: 'أنت مستعد لبدء التخطيط.',
    doneDetail: 'كانت اختياراتك في الدليل للتدريب فقط. افتح مساحة العمل عندما تكون مستعدًا.',
    continue: 'افتح مساحة العمل',
    example: 'معاينة تدريبية · ليست بيانات طالب أو نتيجة أهلية',
    practiceHint: 'اختر عنصرًا لإبرازه. لا يغيّر هذا التدريب خطتك ولا يرسل أي طلب.',
    practiceFeedback: 'تم إبراز عنصر التدريب. لم تتغير اختياراتك في مساحة العمل.',
    help: 'المساعدة والحدود',
    steps: [
      { title: 'استكشف شجرة المقررات', description: 'تصفّح الخطة الدراسية المدعومة وتتبّع علاقات المتطلبات السابقة التي راجعها المشروع لفهم ترابط المقررات.', href: '/workspace/tree', link: 'افتح شجرة المقررات', practice: ['نظرة عامة على الخطة', 'تفاصيل المقرر', 'مسار المتطلبات السابقة'] },
      { title: 'حدّد المقررات المكتملة', description: 'حدّد في مساحة العمل المقررات التي أنهيتها بنجاح فقط. يمكنك مراجعة هذه الاختيارات وتعديلها لاحقًا.', href: '/workspace/completed', link: 'افتح المقررات المكتملة', practice: ['مقرر مكتمل', 'مراجعة الاختيارات', 'تغيير اختيار'] },
      { title: 'أنشئ خطة فصلية', description: 'أضف المقررات التي ترغب في دراستها ضمن فصل قادم. اختيار المقرر ليس قرار أهلية ولا تسجيلًا جامعيًا.', href: '/workspace/planner', link: 'افتح مخطط الفصل', practice: ['مقرر قيد الاختيار', 'مراجعة الخطة', 'السياق الأكاديمي'] },
      { title: 'أجرِ الفحص وافهمه', description: 'اطلب فحص الأهلية من المخطط. اقرأ حالة Core وأسبابها؛ فالمتصفح والمستشار لا يحددان الأهلية.', href: '/workspace/planner', link: 'افتح المخطط', practice: ['إجراء فحص Core', 'قراءة السبب', 'مراجعة المتطلبات'] },
      { title: 'افهم دور المستشار الذكي', description: 'يمكن للمستشار شرح معلومات الفهرس المراجعة وفحص خطتك المشتركة وفق Core. شارك خطتك فقط عندما تريد إرشادًا شخصيًا.', href: '/workspace/advisor', link: 'اعرض قسم المستشار', practice: ['طلب تفسير', 'التحقق من المعلومات المعتمدة', 'مقارنة نتيجة Core'], note: 'تتطلب المحادثة خدمة مفعّلة وصلاحية وصول. تخضع الإجابات الأكاديمية والاستشهادات لأذونات مراجعة ونشر منفصلة. لا يتجاوز المستشار نتائج Core.' },
      { title: 'أنهِ الدليل وانتقل لمساحة العمل', description: 'يمكنك العودة إلى هذا الدليل متى احتجت إليه. تُجرى اختيارات المقررات الفعلية في مساحة العمل وتبقى تحت تحكمك.', href: '/workspace', link: 'معاينة رابط مساحة العمل', practice: ['استكشف عند الاستعداد', 'عُد إلى هذا الدليل', 'اقرأ النطاق والحدود'] },
    ],
  },
};

export function Tutorial() {
  const { locale } = useAppState();
  const navigate = useNavigate();
  const t = copy[locale];
  const [stepIndex, setStepIndex] = useState(0);
  const [finished, setFinished] = useState(false);
  const [practiceIndex, setPracticeIndex] = useState<number | null>(null);
  const heading = useRef<HTMLHeadingElement>(null);
  const activeStep = t.steps[stepIndex];

  function changeStep(index: number) {
    setStepIndex(index);
    setFinished(false);
    setPracticeIndex(null);
    requestAnimationFrame(() => heading.current?.focus());
  }

  function finishTutorial() {
    setFinished(true);
    setPracticeIndex(null);
    requestAnimationFrame(() => heading.current?.focus());
  }

  function restartTutorial() {
    setStepIndex(0);
    setFinished(false);
    setPracticeIndex(null);
    requestAnimationFrame(() => heading.current?.focus());
  }

  return (
    <div className={styles.page} lang={locale} dir={locale === 'ar' ? 'rtl' : 'ltr'}>
      <header className={styles.header}>
        <div><p className={styles.kicker}>{locale === 'ar' ? 'دليل تفاعلي' : 'INTERACTIVE GUIDE'}</p><h1>{t.title}</h1><p>{t.intro}</p></div>
        <Button variant="quiet" onClick={restartTutorial}>{t.restart}</Button>
      </header>

      <ol className={styles.progress} aria-label={t.progress}>
        {t.steps.map((item, index) => <li aria-label={`${locale === 'ar' ? ['١', '٢', '٣', '٤', '٥', '٦'][index] : index + 1}: ${item.title}`} aria-current={!finished && index === stepIndex ? 'step' : undefined} className={index <= stepIndex ? styles.active : ''} key={item.title}>
          <span>{locale === 'ar' ? ['١', '٢', '٣', '٤', '٥', '٦'][index] : index + 1}</span><span>{item.title}</span>
        </li>)}
      </ol>

      <section className={`${styles.lesson} ${finished ? styles.finished : ''}`} aria-labelledby="tutorial-step-title">
        <div className={styles.lessonCopy}>
          <p className={styles.count} role="status">{finished ? `${t.step} ${locale === 'ar' ? '٦' : '6'} ${t.of} ${locale === 'ar' ? '٦' : '6'}` : `${t.step} ${locale === 'ar' ? ['١', '٢', '٣', '٤', '٥', '٦'][stepIndex] : stepIndex + 1} ${t.of} ${locale === 'ar' ? '٦' : '6'}`}</p>
          <h2 id="tutorial-step-title" ref={heading} tabIndex={-1}>{finished ? t.done : activeStep.title}</h2>
          <p>{finished ? t.doneDetail : activeStep.description}</p>
          {!finished && activeStep.note && <aside className={styles.note}><Icon name="info" />{activeStep.note}</aside>}
          {!finished && <Link className={styles.featureLink} to={activeStep.href}>{activeStep.link}<Icon name="arrow" /></Link>}
          {finished && <div className={styles.completion}><span><Icon name="check" /></span><p>{locale === 'ar' ? 'لم تُحفَظ بيانات التدريب ولم تُرسل إلى الخدمة.' : 'Practice choices were not saved or sent to a service.'}</p></div>}
          <div className={styles.actions}>
            {finished ? <Button onClick={() => navigate('/workspace')}>{t.continue}</Button> : <>
              <Button variant="secondary" disabled={stepIndex === 0} onClick={() => changeStep(stepIndex - 1)}>{t.back}</Button>
              {stepIndex < t.steps.length - 1
                ? <Button onClick={() => changeStep(stepIndex + 1)}>{t.next}</Button>
                : <Button onClick={finishTutorial}>{t.finish}</Button>}
              <Button variant="quiet" onClick={() => navigate('/workspace')}>{t.skip}</Button>
            </>}
          </div>
        </div>

        {!finished && <figure className={styles.preview}>
          <figcaption>{t.example}</figcaption>
          <p className={styles.practiceHint}>{t.practiceHint}</p>
          <ol className={styles.practiceList}>
            {activeStep.practice.map((label, index) => <li key={label}>
              <button type="button" aria-pressed={practiceIndex === index} onClick={() => setPracticeIndex(practiceIndex === index ? null : index)}>
                <span className={styles.practiceMark} aria-hidden="true">{practiceIndex === index ? <Icon name="check" /> : <span />}</span>{label}
              </button>
            </li>)}
          </ol>
          <p className={styles.feedback} role="status">{practiceIndex === null ? '' : t.practiceFeedback}</p>
        </figure>}
      </section>

      <Link className={styles.help} to="/about">{t.help}<Icon name="arrow" /></Link>
    </div>
  );
}
