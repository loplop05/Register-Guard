import { useParams } from 'react-router-dom';
import { screenRoutes } from '../../app/router/routes';
import styles from './ScreenPlaceholder.module.css';

export function ScreenPlaceholder({ path }: { path: string }) {
  const { courseId } = useParams();
  const route = screenRoutes.find(item => item.path === path);
  if (!route) return null;
  return <section className={styles.page}><p className={styles.id}>{route.id} · {route.owner}</p><h1>{route.title}</h1><p>This route is reserved for {route.owner}'s screen. Its feature implementation belongs in the assigned feature folder.</p>{route.id==='S09'&&<p>Course reference: <bdi dir="ltr">{courseId ?? ':courseId'}</bdi></p>}<p className={styles.demo}>Shared shell and route placeholder · DEMO</p></section>;
}
