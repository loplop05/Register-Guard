import { useNavigate, Link } from 'react-router-dom';
import { useAppState } from '../../app/state/useAppState';
import { Button } from '../../components/ui/Button';
import styles from './Landing.module.css';

const copy = {
  en: { eyebrow: 'Academic planning · AI specialization pilot', title: 'Your next semester starts with a clearer plan.', intro: 'Explore your courses, understand requirements and prepare your choices before registration.', start: 'Start planning', tutorial: 'How it works', path: 'Your planning journey', nodes: ['Explore your plan', 'Mark completed courses', 'Choose desired courses', 'Review your results'], problem: 'A study plan should not be a guessing game.', detail: 'Find the requirements that matter to your choices, understand what is missing and know which step to take next.', steps: 'Three steps to a clearer plan', cards: [['Explore', 'Find courses and understand their connections.'], ['Choose', 'Tell us what you completed and what you want to take.'], ['Review', 'Check requirements and understand your next step.']], limit: 'A planning aid, not an official registration system. Course availability and enrollment are not checked.', about: 'About & limitations' },
  ar: { eyebrow: 'التخطيط الأكاديمي · النسخة التجريبية لتخصص الذكاء الاصطناعي', title: 'خطط لفصلك القادم بوضوح.', intro: 'استكشف مقرراتك وافهم متطلباتها وجهّز اختياراتك قبل التسجيل.', start: 'ابدأ التخطيط', tutorial: 'طريقة الاستخدام', path: 'رحلة التخطيط', nodes: ['استكشف خطتك', 'حدد المقررات المكتملة', 'اختر المقررات المطلوبة', 'راجع النتائج'], problem: 'خطتك الدراسية لا يجب أن تكون مجرد تخمين.', detail: 'تعرّف على المتطلبات المرتبطة باختياراتك، وافهم ما ينقصك والخطوة التالية.', steps: 'ثلاث خطوات لخطة أوضح', cards: [['استكشف', 'تعرّف على المقررات والروابط بينها.'], ['اختر', 'حدد ما أنهيته وما ترغب بدراسته.'], ['راجع', 'افحص المتطلبات وافهم خطوتك التالية.']], limit: 'أداة مساعدة للتخطيط وليست نظام تسجيل رسمي. لا تتحقق من توفر الشعب أو التسجيل.', about: 'حول الأداة وحدودها' },
};

export function Landing() {
  const { locale } = useAppState();
  const navigate = useNavigate();
  const t = copy[locale];
  return <div className={styles.page} lang={locale} dir={locale === 'ar' ? 'rtl' : 'ltr'}>
    <section className={styles.hero}>
      <div><p className={styles.eyebrow}>{t.eyebrow}</p><h1>{t.title}</h1><p className={styles.lead}>{t.intro}</p>
        <div className={styles.actions}><Button onClick={() => navigate('/workspace')}>{t.start}</Button><Button variant="secondary" onClick={() => navigate('/how-it-works')}>{t.tutorial}</Button></div>
      </div>
      <figure className={styles.journey}><figcaption>{t.path}</figcaption><ol className={styles.path}>{t.nodes.map((node, i) => <li key={node}><span className={styles.nodeIcon} aria-hidden="true">{["01", "02", "03", "04"][i]}</span><span className={styles.nodeLabel}>{node}</span></li>)}</ol></figure>
    </section>
    <section className={styles.problem}><h2>{t.problem}</h2><p>{t.detail}</p></section>
    <section className={styles.steps}><h2>{t.steps}</h2><ol>{t.cards.map(([title, detail], i) => <li key={title}><span aria-hidden="true">0{i + 1}</span><h3>{title}</h3><p>{detail}</p></li>)}</ol></section>
    <aside className={styles.notice}><p>{t.limit}</p><Link to="/about">{t.about}</Link></aside>
  </div>;
}
