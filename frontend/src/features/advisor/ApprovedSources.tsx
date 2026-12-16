import { useId } from 'react';
import { parseApprovedSourceBundle } from './sourceBundle';
import styles from './ApprovedSources.module.css';

type Locale = 'ar' | 'en';

const copy = {
  en: { heading: 'Approved sources', unavailable: 'Sources are hidden until review is approved.', course: 'Course', section: 'Section', page: 'Project document page', open: 'Open authorized source' },
  ar: { heading: 'المصادر المعتمدة', unavailable: 'المصادر غير متاحة حتى اكتمال المراجعة.', course: 'المقرر', section: 'القسم', page: 'صفحة وثيقة المشروع', open: 'فتح المصدر المصرح به' },
};

/** Render only a fully approved and strictly validated citation bundle. */
export function ApprovedSources({ value, locale = 'en' }: { value: unknown; locale?: Locale }) {
  const headingId = useId();
  const language = locale === 'ar' ? 'ar' : 'en';
  const text = copy[language];
  const bundle = parseApprovedSourceBundle(value);
  if (!bundle) {
    return <p className={styles.empty} lang={language} dir={language === 'ar' ? 'rtl' : 'ltr'} role="status">{text.unavailable}</p>;
  }
  return <section className={styles.sources} lang={language} dir={language === 'ar' ? 'rtl' : 'ltr'} aria-labelledby={headingId}>
    <h2 id={headingId}>{text.heading}</h2>
    <ul className={styles.list}>
      {bundle.citations.map((citation, index) => <li className={styles.card} key={`${citation.source_id}-${citation.page}-${index}`}>
        <h3>{citation.source_title}</h3>
        <p className={styles.meta}><span>{text.course}: <bdi dir="ltr">{citation.course_id}</bdi></span>
          <span>{citation.document_version}</span><span>{text.section}: {citation.section}</span><span>{text.page}: {citation.page}</span></p>
        <p className={styles.excerpt}>{citation.excerpt}</p>
        {citation.url && <a href={citation.url} rel="noreferrer">{text.open}</a>}
      </li>)}
    </ul>
  </section>;
}
