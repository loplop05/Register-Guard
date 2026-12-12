import { Link, NavLink, Outlet, useLocation } from 'react-router-dom';
import { useAppState } from '../../app/state/useAppState';
import { screenRoutes } from '../../app/router/routes';
import { Icon } from '../ui/Icon';
import styles from './AppShell.module.css';

const labels = {
  en: ['Home', 'How it works', 'Overview', 'Course tree', 'Completed courses', 'Planner', 'Results', 'Ask RegisterGuard', 'Course details', 'About & limitations'],
  ar: [
    '\u0627\u0644\u0631\u0626\u064a\u0633\u064a\u0629',
    '\u0637\u0631\u064a\u0642\u0629 \u0627\u0644\u0627\u0633\u062a\u062e\u062f\u0627\u0645',
    '\u0646\u0638\u0631\u0629 \u0639\u0627\u0645\u0629',
    '\u0634\u062c\u0631\u0629 \u0627\u0644\u0645\u0642\u0631\u0631\u0627\u062a',
    '\u0627\u0644\u0645\u0642\u0631\u0631\u0627\u062a \u0627\u0644\u0645\u0643\u062a\u0645\u0644\u0629',
    '\u0627\u0644\u0645\u062e\u0637\u0637',
    '\u0627\u0644\u0646\u062a\u0627\u0626\u062c',
    '\u0627\u0633\u0623\u0644 RegisterGuard',
    '\u062a\u0641\u0627\u0635\u064a\u0644 \u0627\u0644\u0645\u0642\u0631\u0631',
    '\u062d\u0648\u0644 \u0627\u0644\u0623\u062f\u0627\u0629 \u0648\u062d\u062f\u0648\u062f\u0647\u0627',
  ],
};
const icons = ['overview', 'book', 'overview', 'tree', 'courses', 'courses', 'check', 'help', 'info', 'info'] as const;

export function AppShell() {
  const { locale, setLocale } = useAppState();
  const { pathname } = useLocation();
  const rtl = locale === 'ar';
  const isPublicRoute = pathname === '/' || pathname === '/how-it-works';

  if (isPublicRoute) {
    return <div className={styles.publicShell} dir={rtl ? 'rtl' : 'ltr'}>
      <a className={styles.skip} href="#main">{rtl ? '\u062a\u062c\u0627\u0648\u0632 \u0625\u0644\u0649 \u0627\u0644\u0645\u062d\u062a\u0648\u0649' : 'Skip to content'}</a>
      <header className={styles.publicHeader}>
        <Link to="/" className={styles.publicBrand}>RegisterGuard</Link>
        <nav className={styles.publicNavigation} aria-label={rtl ? '\u0627\u0644\u062a\u0646\u0642\u0644 \u0627\u0644\u0639\u0627\u0645' : 'Public navigation'}>
          <NavLink to="/" end>{rtl ? '\u0627\u0644\u0631\u0626\u064a\u0633\u064a\u0629' : 'Home'}</NavLink>
          <NavLink to="/how-it-works">{rtl ? '\u0637\u0631\u064a\u0642\u0629 \u0627\u0644\u0627\u0633\u062a\u062e\u062f\u0627\u0645' : 'How it works'}</NavLink>
          <Link to="/workspace">{rtl ? '\u0627\u0628\u062f\u0623 \u0627\u0644\u062a\u062e\u0637\u064a\u0637' : 'Start planning'}</Link>
          <Link to="/about">{rtl ? '\u062d\u0648\u0644 \u0627\u0644\u0623\u062f\u0627\u0629' : 'About'}</Link>
        </nav>
        <button type="button" className={styles.language} onClick={() => setLocale(rtl ? 'en' : 'ar')} lang={rtl ? 'en' : 'ar'}>
          {rtl ? 'English' : '\u0627\u0644\u0639\u0631\u0628\u064a\u0629'}
        </button>
      </header>
      <main id="main" className={styles.publicMain}><Outlet /></main>
    </div>;
  }

  return <div className={styles.shell} dir={rtl ? 'rtl' : 'ltr'}>
    <a className={styles.skip} href="#main">{rtl ? '\u062a\u062c\u0627\u0648\u0632 \u0625\u0644\u0649 \u0627\u0644\u0645\u062d\u062a\u0648\u0649' : 'Skip to content'}</a>
    <aside id="primary-navigation" className={styles.sidebar} aria-label={rtl ? '\u0627\u0644\u062a\u0646\u0642\u0644 \u0627\u0644\u0631\u0626\u064a\u0633\u064a' : 'Primary navigation'}>
      <Link to="/workspace" className={styles.brand}>
        <span className={styles.brandMark} aria-hidden="true"><Icon name="tree" /></span>
        <span>RegisterGuard<small>{rtl ? '\u062a\u062e\u0637\u064a\u0637 \u0623\u0643\u0627\u062f\u064a\u0645\u064a' : 'Academic planning'}</small></span>
      </Link>
      <div className={styles.rule} />
      <p className={styles.groupLabel}>{rtl ? '\u0645\u0633\u0627\u062d\u0629 \u0627\u0644\u0639\u0645\u0644' : 'WORKSPACE'}</p>
      <nav className={styles.navigation}>
        {screenRoutes.map((route, index) => route.path === '/' || route.path === '/how-it-works' || ('showInNavigation' in route && route.showInNavigation === false) ? null : <NavLink
          key={route.id}
          to={route.path}
          end={route.path === '/workspace'}
          className={({ isActive }) => `${styles.navItem} ${isActive ? styles.active : ''}`}
        >
          <Icon name={icons[index]} />
          <span>{labels[locale][index]}</span>
          <small>{route.id}</small>
        </NavLink>)}
      </nav>
      <div className={styles.sidebarFooter}>
        <span className={styles.catalogDot} />
        <span>{rtl ? '\u0641\u0647\u0631\u0633 \u0627\u0644\u0645\u0634\u0631\u0648\u0639 \u0627\u0644\u0645\u0631\u0627\u062c\u0639' : 'Project-reviewed catalog'}</span>
      </div>
    </aside>
    <div className={styles.column}>
      <header className={styles.topbar}>
        <div className={styles.context}>{rtl ? '\u0645\u0633\u0627\u0639\u062f \u062a\u062e\u0637\u064a\u0637 \u0627\u0644\u0645\u0642\u0631\u0631\u0627\u062a' : 'Academic planning aid'}</div>
        <button type="button" className={styles.language} onClick={() => setLocale(rtl ? 'en' : 'ar')} lang={rtl ? 'en' : 'ar'}>
          {rtl ? 'English' : '\u0627\u0644\u0639\u0631\u0628\u064a\u0629'}
        </button>
      </header>
      <main id="main" className={styles.main}><Outlet /></main>
    </div>
  </div>;
}
