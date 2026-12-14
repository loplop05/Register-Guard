import { Link, useNavigate } from 'react-router-dom';
import { useAppState } from '../../app/state/useAppState';
import { Button } from '../../components/ui/Button';
import { Icon } from '../../components/ui/Icon';
import styles from './Landing.module.css';

type Feature = {
  title: string;
  description: string;
  href: string;
  icon: 'tree' | 'courses' | 'check' | 'help' | 'overview';
  visual: string[];
};

type LandingCopy = {
  eyebrow: string;
  title: string;
  lead: string;
  start: string;
  guide: string;
  illustration: string;
  problemsTitle: string;
  problems: { title: string; description: string }[];
  productTitle: string;
  productLead: string;
  workflow: { title: string; description: string; icon: string }[];
  authority: string;
  featuresTitle: string;
  featuresLead: string;
  features: Feature[];
  audienceTitle: string;
  audienceLead: string;
  audience: { title: string; description: string }[];
  stepsTitle: string;
  steps: { title: string; description: string }[];
  trustTitle: string;
  trustLead: string;
  trustList: string[];
  about: string;
  finalTitle: string;
  finalLead: string;
  limitations: string;
};

const copy: Record<'en' | 'ar', LandingCopy> = {
  en: {
    eyebrow: 'A clearer way to plan your semester',
    title: 'Your next semester, without the guesswork.',
    lead: 'Explore your study plan, understand prerequisite paths, and make course choices with a clearer view of what comes next.',
    start: 'Start planning',
    guide: 'Explore the user guide',
    illustration: 'Illustrative course-tree layout · no student or eligibility data',
    problemsTitle: 'Planning is easier when the path is clear',
    problems: [
      { title: 'A study plan that is hard to scan', description: 'Find your place in the curriculum and see how courses connect.' },
      { title: 'Prerequisites that are easy to miss', description: 'Follow the reviewed prerequisite relationships before you plan ahead.' },
      { title: 'Choices without enough context', description: 'Compare your completed courses and next steps in one planning flow.' },
    ],
    productTitle: 'A planning aid built around your curriculum',
    productLead: 'RegisterGuard brings the reviewed pilot catalog and your choices into one place. The deterministic Core checks eligibility; the Advisor can explain supported information when its release is approved.',
    workflow: [
      { title: 'Reviewed curriculum', description: 'The project-reviewed AI-specialization pilot catalog.', icon: '01' },
      { title: 'Deterministic Core', description: 'The only part of RegisterGuard that decides course status.', icon: '02' },
      { title: 'Advisor explanations', description: 'A separate, release-gated way to understand supported information.', icon: '03' },
    ],
    authority: 'Advisor explanations do not change or override a Core result.',
    featuresTitle: 'The tools for a more considered plan',
    featuresLead: 'Move from understanding the curriculum to reviewing a plan, one step at a time.',
    features: [
      { title: 'Interactive course tree', description: 'Explore curriculum groups and reviewed prerequisite connections.', href: '/workspace/tree', icon: 'tree', visual: ['Course tree', 'Course relationships', 'Course details'] },
      { title: 'Completed courses', description: 'Keep your completed-course choices clear and easy to review.', href: '/workspace/completed', icon: 'courses', visual: ['My completed courses', 'Review selections', 'Update when needed'] },
      { title: 'Semester planner', description: 'Collect the courses you want to consider for a future semester.', href: '/workspace/planner', icon: 'overview', visual: ['Courses to consider', 'Academic context', 'Run a check when ready'] },
      { title: 'Eligibility results', description: 'Read Core statuses, reasons, and missing requirements together.', href: '/workspace/results', icon: 'check', visual: ['Core result', 'Reason and requirements', 'Refine your plan'] },
      { title: 'AI academic advisor', description: 'Get explanations from supported information when the Advisor release is approved.', href: '/workspace/advisor', icon: 'help', visual: ['Ask for an explanation', 'Grounded in approved information', 'Never changes eligibility'] },
    ],
    audienceTitle: 'Designed for a focused pilot',
    audienceLead: 'RegisterGuard currently covers the project-reviewed Al-Zaytoonah University of Jordan AI-specialization pilot catalog.',
    audience: [
      { title: 'Students in the AI specialization', description: 'Explore the supported study plan and its course relationships.' },
      { title: 'Students learning their curriculum', description: 'Understand where prerequisites fit before choosing what to study next.' },
      { title: 'Students preparing to register', description: 'Review an advisory plan before using the university’s official registration process.' },
    ],
    stepsTitle: 'From study plan to informed next step',
    steps: [
      { title: 'Explore the curriculum', description: 'Browse the course tree and follow prerequisite relationships.' },
      { title: 'Mark completed courses', description: 'Record your completed-course choices in the workspace.' },
      { title: 'Select desired courses', description: 'Build a semester plan from courses you want to consider.' },
      { title: 'Run the eligibility check', description: 'Ask the deterministic Core to evaluate the selected plan.' },
      { title: 'Review and refine', description: 'Read the reasons and requirements, then adjust your plan if needed.' },
    ],
    trustTitle: 'Clear about what the results mean',
    trustLead: 'RegisterGuard is an academic planning aid. Its pilot catalog is project-reviewed, not certified university registration policy.',
    trustList: [
      'The deterministic Core alone sets course eligibility statuses.',
      'Unknown, incomplete, or ambiguous rules stay under review.',
      'The Advisor cannot override Core results and remains release-gated.',
      'RegisterGuard does not check seats, sections, timetable conflicts, or official enrollment.',
    ],
    about: 'Read scope and limitations',
    finalTitle: 'Plan with a clearer view of what comes next.',
    finalLead: 'Explore the curriculum, then make a plan that you can review and refine.',
    limitations: 'For planning guidance only. RegisterGuard is not university registration and does not guarantee enrollment.',
  },
  ar: {
    eyebrow: 'طريقة أوضح للتخطيط لفصلك الدراسي',
    title: 'خطّط لفصلك القادم بوضوح أكبر.',
    lead: 'استكشف خطتك الدراسية، وافهم المتطلبات السابقة، واتخذ قرارات المقررات مع رؤية أوضح للخطوة التالية.',
    start: 'ابدأ التخطيط',
    guide: 'استكشف دليل الاستخدام',
    illustration: 'تصميم توضيحي لشجرة المقررات · لا يعرض بيانات طالب أو نتيجة أهلية',
    problemsTitle: 'يصبح التخطيط أسهل عندما تتضح المسارات',
    problems: [
      { title: 'خطة يصعب استعراضها', description: 'اعرف موقعك في الخطة وكيف ترتبط المقررات ببعضها.' },
      { title: 'متطلبات سابقة يسهل إغفالها', description: 'تتبّع علاقات المتطلبات السابقة التي راجعها المشروع قبل التخطيط.' },
      { title: 'اختيارات تفتقر إلى السياق', description: 'راجع مقرراتك المكتملة وخطواتك التالية ضمن مسار تخطيط واحد.' },
    ],
    productTitle: 'أداة تخطيط تتمحور حول خطتك الدراسية',
    productLead: 'يجمع RegisterGuard فهرس المقررات التجريبي الذي راجعه المشروع مع اختياراتك في مكان واحد. يفحص Core الحتمي الأهلية، ويمكن للمستشار شرح المعلومات المدعومة عند اعتماد إطلاقه.',
    workflow: [
      { title: 'خطة دراسية مراجعة', description: 'فهرس تجريبي لتخصص الذكاء الاصطناعي راجعه المشروع.', icon: '٠١' },
      { title: 'Core الحتمي', description: 'الجهة الوحيدة في RegisterGuard التي تحدد حالة المقرر.', icon: '٠٢' },
      { title: 'تفسيرات المستشار', description: 'وسيلة منفصلة ومقيّدة بالاعتماد لشرح المعلومات المدعومة.', icon: '٠٣' },
    ],
    authority: 'لا تغيّر تفسيرات المستشار نتيجة Core ولا تتجاوزها.',
    featuresTitle: 'أدوات تساعدك على إعداد خطة مدروسة',
    featuresLead: 'انتقل من فهم الخطة إلى مراجعة اختياراتك، خطوةً خطوة.',
    features: [
      { title: 'شجرة المقررات التفاعلية', description: 'استكشف مجموعات الخطة وروابط المتطلبات السابقة التي راجعها المشروع.', href: '/workspace/tree', icon: 'tree', visual: ['شجرة المقررات', 'روابط المقررات', 'تفاصيل المقرر'] },
      { title: 'المقررات المكتملة', description: 'احتفظ باختيارات المقررات المكتملة واضحة وسهلة المراجعة.', href: '/workspace/completed', icon: 'courses', visual: ['مقرراتي المكتملة', 'مراجعة الاختيارات', 'تحديث عند الحاجة'] },
      { title: 'مخطط الفصل الدراسي', description: 'اجمع المقررات التي ترغب في دراستها ضمن فصل قادم.', href: '/workspace/planner', icon: 'overview', visual: ['مقررات قيد الاختيار', 'السياق الأكاديمي', 'إجراء الفحص عند الاستعداد'] },
      { title: 'نتائج الأهلية', description: 'اقرأ حالات Core وأسبابها ومتطلباتها الناقصة معًا.', href: '/workspace/results', icon: 'check', visual: ['نتيجة Core', 'السبب والمتطلبات', 'مراجعة الخطة'] },
      { title: 'المستشار الأكاديمي بالذكاء الاصطناعي', description: 'احصل على شرح للمعلومات المدعومة عند اعتماد إطلاق المستشار.', href: '/workspace/advisor', icon: 'help', visual: ['طلب تفسير', 'معلومات معتمدة', 'لا يغيّر الأهلية'] },
    ],
    audienceTitle: 'مصمم لنطاق تجريبي محدد',
    audienceLead: 'يغطي RegisterGuard حاليًا فهرس الخطة التجريبية لتخصص الذكاء الاصطناعي في جامعة الزيتونة الأردنية، بعد مراجعته ضمن المشروع.',
    audience: [
      { title: 'طلبة تخصص الذكاء الاصطناعي', description: 'استكشف الخطة الدراسية المدعومة والعلاقات بين مقرراتها.' },
      { title: 'الطلبة الذين يتعرفون إلى خطتهم', description: 'افهم المتطلبات السابقة قبل اختيار ما ستدرسه لاحقًا.' },
      { title: 'الطلبة المستعدون للتسجيل', description: 'راجع خطة استرشادية قبل استخدام إجراءات التسجيل الرسمية في الجامعة.' },
    ],
    stepsTitle: 'من الخطة الدراسية إلى الخطوة التالية',
    steps: [
      { title: 'استكشف الخطة الدراسية', description: 'تصفّح شجرة المقررات وتتبّع علاقات المتطلبات السابقة.' },
      { title: 'حدّد المقررات المكتملة', description: 'سجّل اختيارات المقررات المكتملة في مساحة العمل.' },
      { title: 'اختر المقررات المطلوبة', description: 'أنشئ خطة فصلية من المقررات التي ترغب في دراستها.' },
      { title: 'أجرِ فحص الأهلية', description: 'اطلب من Core الحتمي تقييم الخطة التي اخترتها.' },
      { title: 'راجع الخطة وطوّرها', description: 'اقرأ الأسباب والمتطلبات، ثم عدّل خطتك عند الحاجة.' },
    ],
    trustTitle: 'نتائج واضحة بحدودها',
    trustLead: 'RegisterGuard أداة للتخطيط الأكاديمي. فهرسه التجريبي راجعه المشروع، لكنه ليس سياسة تسجيل جامعية معتمدة.',
    trustList: [
      'Core الحتمي وحده يحدد حالات أهلية المقررات.',
      'تبقى القواعد أو المعلومات المجهولة أو الناقصة أو الملتبسة قيد المراجعة.',
      'لا يتجاوز المستشار نتائج Core، وما زال إطلاقه مقيّدًا بالاعتماد.',
      'لا يفحص RegisterGuard المقاعد أو الشعب أو تعارض الجدول أو قرارات التسجيل الرسمية.',
    ],
    about: 'اقرأ النطاق والحدود',
    finalTitle: 'خطّط مع رؤية أوضح لخطوتك التالية.',
    finalLead: 'استكشف خطتك، ثم أعدّ اختيارات يمكنك مراجعتها وتطويرها.',
    limitations: 'للاسترشاد في التخطيط فقط. RegisterGuard ليس نظام تسجيل جامعي ولا يضمن القبول في المقررات.',
  },
};

export function Landing() {
  const { locale } = useAppState();
  const navigate = useNavigate();
  const t = copy[locale];

  return (
    <div className={styles.page} lang={locale} dir={locale === 'ar' ? 'rtl' : 'ltr'}>
      <section className={`${styles.hero} ${styles.reveal}`} aria-labelledby="landing-title">
        <div className={styles.heroCopy}>
          <p className={styles.eyebrow}><Icon name="tree" />{t.eyebrow}</p>
          <h1 id="landing-title">{t.title}</h1>
          <p className={styles.lead}>{t.lead}</p>
          <div className={styles.actions}>
            <Button onClick={() => navigate('/workspace')}>{t.start}</Button>
            <Button variant="secondary" onClick={() => navigate('/how-it-works')}>{t.guide}</Button>
          </div>
          <p className={styles.scopeLine}>{locale === 'ar' ? 'خطة تجريبية محددة · تخطيط استرشادي' : 'Focused pilot catalog · advisory planning'}</p>
        </div>

        <figure className={styles.treeFigure}>
          <div className={styles.treeTopline}><span>{locale === 'ar' ? 'عرض توضيحي' : 'Illustrative view'}</span><span>{locale === 'ar' ? 'مسار المقرر' : 'Course pathway'}</span></div>
          <div className={styles.treeCanvas} aria-hidden="true">
            <svg className={styles.connections} viewBox="0 0 460 250" preserveAspectRatio="none">
              <path d="M120 57 C120 115 220 105 220 170 M340 57 C340 115 220 105 220 170" />
              <path d="M220 170 C220 202 340 194 340 220" />
            </svg>
            <div className={`${styles.courseNode} ${styles.nodeOne}`}><span className={styles.nodeDot} />{locale === 'ar' ? 'مقرر تأسيسي' : 'Foundation course'}</div>
            <div className={`${styles.courseNode} ${styles.nodeTwo}`}><span className={styles.nodeDot} />{locale === 'ar' ? 'مسار دراسي' : 'Study pathway'}</div>
            <div className={`${styles.courseNode} ${styles.nodeThree}`}><span className={styles.nodeDot} />{locale === 'ar' ? 'خطوة لاحقة' : 'Next step'}</div>
            <div className={`${styles.courseNode} ${styles.nodeFour}`}><span className={styles.nodeDot} />{locale === 'ar' ? 'خطة الطالب' : 'Your plan'}</div>
          </div>
          <figcaption>{t.illustration}</figcaption>
        </figure>
      </section>

      <section className={`${styles.section} ${styles.reveal}`} aria-labelledby="problems-title">
        <div className={styles.sectionHeading}><p className={styles.kicker}>{locale === 'ar' ? 'لماذا RegisterGuard؟' : 'WHY REGISTERGUARD'}</p><h2 id="problems-title">{t.problemsTitle}</h2></div>
        <div className={styles.problemGrid}>{t.problems.map((item, index) => <article className={styles.problem} key={item.title}><span className={styles.index}>{String(index + 1).padStart(2, '0')}</span><h3>{item.title}</h3><p>{item.description}</p></article>)}</div>
      </section>

      <section className={`${styles.product} ${styles.reveal}`} aria-labelledby="product-title">
        <div className={styles.productCopy}><p className={styles.kicker}>{locale === 'ar' ? 'كيف يعمل' : 'HOW IT WORKS'}</p><h2 id="product-title">{t.productTitle}</h2><p>{t.productLead}</p></div>
        <div className={styles.workflow}>
          {t.workflow.map((item, index) => <article className={styles.workflowItem} key={item.title}><span className={styles.workflowNumber}>{item.icon}</span><div><h3>{item.title}</h3><p>{item.description}</p></div>{index < t.workflow.length - 1 && <span className={styles.flowArrow} aria-hidden="true"><Icon name="arrow" /></span>}</article>)}
          <p className={styles.authority}><Icon name="info" />{t.authority}</p>
        </div>
      </section>

      <section className={`${styles.section} ${styles.reveal}`} aria-labelledby="features-title">
        <div className={styles.sectionHeading}><p className={styles.kicker}>{locale === 'ar' ? 'مساحة العمل' : 'THE WORKSPACE'}</p><h2 id="features-title">{t.featuresTitle}</h2><p>{t.featuresLead}</p></div>
        <div className={styles.featureGrid}>{t.features.map((feature, index) => <Link className={`${styles.feature} ${index === 0 || index === 3 ? styles.featureWide : ''}`} to={feature.href} key={feature.href}>
          <div className={styles.featureTop}><span className={styles.featureIcon}><Icon name={feature.icon} /></span><span className={styles.featureLink}>{locale === 'ar' ? 'استكشف' : 'Explore'} <Icon name="arrow" /></span></div>
          <div className={styles.featureText}><h3>{feature.title}</h3><p>{feature.description}</p></div>
          <div className={styles.featureVisual} aria-hidden="true">{feature.visual.map((line, lineIndex) => <div className={styles.visualLine} key={line}><span className={styles.visualMark}>{lineIndex === 0 ? <Icon name={feature.icon} /> : <span />}</span><span>{line}</span>{index === 1 && lineIndex === 0 && <span className={styles.visualState}>{locale === 'ar' ? 'مراجعة' : 'Review'}</span>}</div>)}</div>
        </Link>)}</div>
      </section>

      <section className={`${styles.audience} ${styles.reveal}`} aria-labelledby="audience-title">
        <div className={styles.audienceIntro}><p className={styles.kicker}>{locale === 'ar' ? 'النطاق المدعوم' : 'SUPPORTED SCOPE'}</p><h2 id="audience-title">{t.audienceTitle}</h2><p>{t.audienceLead}</p></div>
        <div className={styles.audienceList}>{t.audience.map((item, index) => <article key={item.title}><span>{String(index + 1).padStart(2, '0')}</span><div><h3>{item.title}</h3><p>{item.description}</p></div></article>)}</div>
      </section>

      <section className={`${styles.section} ${styles.reveal}`} aria-labelledby="steps-title">
        <div className={styles.sectionHeading}><p className={styles.kicker}>{locale === 'ar' ? 'مسار التخطيط' : 'YOUR PLANNING FLOW'}</p><h2 id="steps-title">{t.stepsTitle}</h2></div>
        <ol className={styles.timeline}>{t.steps.map((step, index) => <li key={step.title}><span className={styles.timelineNumber}>{String(index + 1).padStart(2, '0')}</span><div><h3>{step.title}</h3><p>{step.description}</p></div></li>)}</ol>
      </section>

      <section className={`${styles.trust} ${styles.reveal}`} aria-labelledby="trust-title">
        <div><p className={styles.kicker}>{locale === 'ar' ? 'الثقة والحدود' : 'SCOPE & TRUST'}</p><h2 id="trust-title">{t.trustTitle}</h2><p>{t.trustLead}</p><LinkAbout label={t.about} /></div>
        <ul>{t.trustList.map((item) => <li key={item}><Icon name="check" />{item}</li>)}</ul>
      </section>

      <section className={`${styles.finalCta} ${styles.reveal}`} aria-labelledby="final-title">
        <p className={styles.kicker}>{locale === 'ar' ? 'خطوتك التالية' : 'YOUR NEXT STEP'}</p>
        <h2 id="final-title">{t.finalTitle}</h2><p>{t.finalLead}</p>
        <div className={styles.actions}><Button onClick={() => navigate('/workspace')}>{t.start}</Button><Button variant="secondary" onClick={() => navigate('/how-it-works')}>{t.guide}</Button><LinkAbout label={t.about} /></div>
        <small>{t.limitations}</small>
      </section>
    </div>
  );
}

function LinkAbout({ label }: { label: string }) {
  return <Link className={styles.textLink} to="/about">{label}<Icon name="arrow" /></Link>;
}
