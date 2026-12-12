import { Link } from 'react-router-dom';
import { useAppState } from '../state/useAppState';
import { screenRoutes } from './routes';
import styles from './ScreenPlaceholder.module.css';

export function ScreenPlaceholder({ path }: { path: string }) {
  const { locale } = useAppState();
  const route = screenRoutes.find(item => item.path === path);
  if (!route) return null;
  const planner = route.id === 'S06';
  return <section className={styles.page}>
    <h1>{planner ? (locale === 'ar' ? 'مخطط الفصل' : 'Semester planner') : (locale === 'ar' ? 'النتائج' : 'Results')}</h1>
    <p>{locale === 'ar'
      ? 'هذه الصفحة قيد الإعداد. يمكنك استكشاف شجرة المقررات ومقرراتك المكتملة الآن.'
      : 'This page is being prepared. You can explore the course tree and your completed courses now.'}</p>
    <div className={styles.links}>
      <Link to="/workspace/tree">{locale === 'ar' ? 'شجرة المقررات' : 'Course tree'}</Link>
      <Link to="/workspace/completed">{locale === 'ar' ? 'المقررات المكتملة' : 'Completed courses'}</Link>
    </div>
  </section>;
}
