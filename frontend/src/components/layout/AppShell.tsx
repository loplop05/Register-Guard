import { useEffect, useRef, useState } from 'react';
import { Link, NavLink, Outlet } from 'react-router-dom';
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
  const rtl = locale === 'ar';
  const [mobileNavOpen, setMobileNavOpen] = useState(false);
  const menuButtonRef = useRef<HTMLButtonElement>(null);
  const sidebarRef = useRef<HTMLElement>(null);

  const closeMobileNavigation = () => {
    setMobileNavOpen(false);
    menuButtonRef.current?.focus();
  };

  useEffect(() => {
    if (!mobileNavOpen) return undefined;
    const sidebar = sidebarRef.current;
    const focusable = sidebar?.querySelectorAll<HTMLElement>(
      'a[href], button:not([disabled]), [tabindex]:not([tabindex="-1"])',
    );
    focusable?.item(0)?.focus();
    const handleNavigationKeys = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        closeMobileNavigation();
      } else if (event.key === 'Tab' && focusable?.length) {
        const first = focusable.item(0);
        const last = focusable.item(focusable.length - 1);
        if (event.shiftKey && document.activeElement === first) {
          event.preventDefault();
          last?.focus();
        } else if (!event.shiftKey && document.activeElement === last) {
          event.preventDefault();
          first?.focus();
        }
      }
    };
    document.addEventListener('keydown', handleNavigationKeys);
    return () => document.removeEventListener('keydown', handleNavigationKeys);
  }, [mobileNavOpen]);

  return <div className={styles.shell} dir={rtl ? 'rtl' : 'ltr'}>
    <a className={styles.skip} href="#main">{rtl ? '\u062a\u062c\u0627\u0648\u0632 \u0625\u0644\u0649 \u0627\u0644\u0645\u062d\u062a\u0648\u0649' : 'Skip to content'}</a>
    <button
      type="button"
      className={`${styles.mobileBackdrop} ${mobileNavOpen ? styles.mobileBackdropOpen : ''}`}
      aria-label={rtl ? '\u0625\u063a\u0644\u0627\u0642 \u0627\u0644\u0642\u0627\u0626\u0645\u0629' : 'Close navigation'}
      tabIndex={mobileNavOpen ? 0 : -1}
      onClick={closeMobileNavigation}
    />
    <aside ref={sidebarRef} id="primary-navigation" className={`${styles.sidebar} ${mobileNavOpen ? styles.sidebarOpen : ''}`} aria-label={rtl ? '\u0627\u0644\u062a\u0646\u0642\u0644 \u0627\u0644\u0631\u0626\u064a\u0633\u064a' : 'Primary navigation'}>
      <Link to="/workspace" className={styles.brand} onClick={closeMobileNavigation}>
        <span className={styles.brandMark} aria-hidden="true"><Icon name="tree" /></span>
        <span>RegisterGuard<small>{rtl ? '\u062a\u062e\u0637\u064a\u0637 \u0623\u0643\u0627\u062f\u064a\u0645\u064a' : 'Academic planning'}</small></span>
      </Link>
      <div className={styles.rule} />
      <p className={styles.groupLabel}>{rtl ? '\u0645\u0633\u0627\u062d\u0629 \u0627\u0644\u0639\u0645\u0644' : 'WORKSPACE'}</p>
      <nav className={styles.navigation}>
        {screenRoutes.map((route, index) => <NavLink
          key={route.id}
          to={route.path}
          end={route.path === '/'}
          className={({ isActive }) => `${styles.navItem} ${isActive ? styles.active : ''}`}
          onClick={closeMobileNavigation}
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
        <button
          ref={menuButtonRef}
          type="button"
          className={styles.mobileMenu}
          aria-label={mobileNavOpen
            ? (rtl ? '\u0625\u063a\u0644\u0627\u0642 \u0627\u0644\u0642\u0627\u0626\u0645\u0629' : 'Close navigation')
            : (rtl ? '\u0641\u062a\u062d \u0627\u0644\u0642\u0627\u0626\u0645\u0629' : 'Open navigation')}
          aria-expanded={mobileNavOpen}
          aria-controls="primary-navigation"
          onClick={() => setMobileNavOpen((open) => !open)}
        >
          <span className={styles.menuIcon} aria-hidden="true" />
        </button>
        <div className={styles.context}>{rtl ? '\u0645\u0633\u0627\u0639\u062f \u062a\u062e\u0637\u064a\u0637 \u0627\u0644\u0645\u0642\u0631\u0631\u0627\u062a' : 'Academic planning aid'}</div>
        <button type="button" className={styles.language} onClick={() => setLocale(rtl ? 'en' : 'ar')} lang={rtl ? 'en' : 'ar'}>
          {rtl ? 'English' : '\u0627\u0644\u0639\u0631\u0628\u064a\u0629'}
        </button>
      </header>
      <main id="main" className={styles.main}><Outlet /></main>
    </div>
  </div>;
}
