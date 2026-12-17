import styles from './Advisor.module.css';
import type { AcademicPresentation } from './academicPresentation';

const labels = {
  en: {
    local: 'Local internal pilot', overview: 'Course overview',
    topics: 'Main topics', outcomes: 'Learning outcomes', focused: 'Course content',
    partial: 'This answer covers part of the request. Any original-language excerpts are shown as recorded.',
    sources: 'Local source references', project: 'Unofficial project adaptation, page',
    original: 'Recorded original source page', originalPages: 'Recorded original source pages', reference: 'Source',
  },
  ar: {
    local: 'عرض داخلي محلي', overview: 'نبذة عن المقرر',
    topics: 'الموضوعات الرئيسية', outcomes: 'مخرجات التعلم', focused: 'محتوى المقرر',
    partial: 'تغطي الإجابة جزءًا من السؤال. تُعرض مقتطفات المصدر بلغتها المسجلة.',
    sources: 'مراجع العرض المحلي', project: 'نسخة المشروع غير الرسمية، صفحة',
    original: 'صفحة المصدر الأصلي المسجلة', originalPages: 'صفحات المصدر الأصلي المسجلة', reference: 'المصدر',
  },
};

export function AcademicAnswer({ value }: { value: AcademicPresentation }) {
  const t = labels[value.language];
  return <section className={styles.academic} dir={value.language === 'ar' ? 'rtl' : 'ltr'} lang={value.language}>
    {value.scope === 'local_pilot' && <p className={styles.kind}>{t.local}</p>}
    <h3>{value.course_title} <bdi dir="ltr">({value.course_id})</bdi></h3>
    <h4>{t[value.operation]}</h4>
    <ul>{value.sections.map((part, index) => <li key={index} lang={part.language} dir={part.language === 'ar' ? 'rtl' : 'ltr'}>
      {part.text} <sup aria-label={part.references.map(ref => t.reference + ' ' + ref).join(', ')}>[{part.references.join(', ')}]</sup>
    </li>)}</ul>
    {value.coverage === 'partial' && <p>{t.partial}</p>}
    {value.pilot_references.length > 0 && <section aria-label={t.sources}>
      <h4>{t.sources}</h4>
      <ol>{value.pilot_references.map((reference, index) => <li key={index}>
        {reference.section}. {t.project} <bdi>{reference.active_page}</bdi>. {reference.recorded_original_pages ? t.originalPages : t.original} <bdi>{reference.recorded_original_pages?.join(', ') ?? reference.recorded_original_page}</bdi>.
      </li>)}</ol>
    </section>}
  </section>;
}
