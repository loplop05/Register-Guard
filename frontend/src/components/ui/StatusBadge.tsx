import type { CourseStatus } from '../../lib/contracts';
import styles from './StatusBadge.module.css';

const labels: Record<CourseStatus, { en: string; ar: string }> = {
  eligible: { en: 'Eligible for review', ar: 'مؤهل للمراجعة' },
  ineligible: { en: 'Not eligible', ar: 'غير مؤهل' },
  already_completed: { en: 'Already completed', ar: 'مكتمل مسبقًا' },
  needs_review: { en: 'Needs review', ar: 'يحتاج إلى مراجعة' },
};
export function StatusBadge({ status, locale }: { status: CourseStatus; locale: 'en' | 'ar' }) {
  return <span className={`${styles.badge} ${styles[status]}`}><span aria-hidden="true" className={styles.mark}/>{labels[status][locale]}</span>;
}
