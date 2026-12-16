import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react';
import { Link, NavLink, Outlet, useLocation } from 'react-router-dom';
import { useAppState } from '../../app/state/useAppState';
import { screenRoutes } from '../../app/router/routes';
import { Icon } from '../ui/Icon';
import { ThemeControl } from './ThemeControl';
import styles from './AppShell.module.css';

type RouteId = typeof screenRoutes[number]['id'];
type Menu = 'planning' | 'more' | 'mobile' | 'public' | null;
const paths = Object.fromEntries(screenRoutes.map(({ id, path }) => [id, path])) as Record<RouteId, string>;
const copy = {
  en: {
    S01: 'Home', S02: 'How it works', S03: 'Overview', S04: 'Course tree',
    S05: 'Completed courses', S06: 'Semester planner', S07: 'Results',
    S08: 'AI Advisor', S09: 'Course details', S10: 'About & limitations',
    planning: 'Planning', more: 'More', menu: 'Menu', start: 'Start planning',
    skip: 'Skip to content', primary: 'Primary navigation', public: 'Public navigation',
    catalog: 'Project-reviewed catalog',
  },
  ar: {
    S01: 'الرئيسية', S02: 'طريقة الاستخدام', S03: 'نظرة عامة', S04: 'شجرة المقررات',
    S05: 'المقررات المكتملة', S06: 'مخطط الفصل', S07: 'النتائج',
    S08: 'المساعد الذكي', S09: 'تفاصيل المقرر', S10: 'حول الأداة وحدودها',
    planning: 'التخطيط', more: 'المزيد', menu: 'القائمة', start: 'ابدأ التخطيط',
    skip: 'تجاوز إلى المحتوى', primary: 'التنقل الرئيسي', public: 'التنقل العام',
    catalog: 'فهرس المشروع المراجع',
  },
} as const;

export function AppShell() {
  const { locale, setLocale } = useAppState();
  const { pathname } = useLocation();
  const [menuState, setMenuState] = useState<{ menu: Menu; path: string; language: string }>({
    menu: null, path: pathname, language: locale,
  });
  const headerRef = useRef<HTMLElement>(null);
  const brandRef = useRef<HTMLAnchorElement>(null);
  const triggerRefs = useRef<Partial<Record<Exclude<Menu, null>, HTMLButtonElement | null>>>({});
  const t = copy[locale];
  const openMenu = menuState.path === pathname && menuState.language === locale ? menuState.menu : null;
  const setOpenMenu = useCallback((menu: Menu) => setMenuState({ menu, path: pathname, language: locale }), [pathname, locale]);
  const isPublic = pathname === '/' || pathname === '/how-it-works';
  const planningActive = pathname === paths.S05 || pathname === paths.S06;
  const moreActive = pathname === paths.S01 || pathname === paths.S02 || pathname === paths.S10;
  const compactMoreActive = moreActive || pathname === paths.S07 || pathname === paths.S08;
  const widePage = [paths.S04, paths.S05, paths.S06, paths.S07].includes(pathname);

  useEffect(() => {
    function onPointerDown(event: PointerEvent) {
      if (headerRef.current && !headerRef.current.contains(event.target as Node)) setOpenMenu(null);
    }
    function onKeyDown(event: KeyboardEvent) {
      if (event.key === 'Escape' && openMenu) {
        setOpenMenu(null);
        triggerRefs.current[openMenu]?.focus();
      }
    }
    function onResize() {
      const active = document.activeElement;
      if (active instanceof HTMLElement && headerRef.current?.contains(active) && !active.getClientRects().length) {
        setOpenMenu(null);
        brandRef.current?.focus();
      }
    }
    document.addEventListener('pointerdown', onPointerDown);
    document.addEventListener('keydown', onKeyDown);
    window.addEventListener('resize', onResize);
    return () => {
      document.removeEventListener('pointerdown', onPointerDown);
      document.removeEventListener('keydown', onKeyDown);
      window.removeEventListener('resize', onResize);
    };
  }, [openMenu, setOpenMenu]);

  function routeLink(id: RouteId, className = styles.navLink) {
    return <NavLink key={id} to={paths[id]} end className={({ isActive }) => `${className} ${isActive ? styles.active : ''}`} onClick={() => setOpenMenu(null)}>{t[id]}</NavLink>;
  }
  function disclosure(menu: Exclude<Menu, null>, label: string, children: ReactNode, selected = false, extraClass = '') {
    const expanded = openMenu === menu;
    return <div className={`${styles.disclosure} ${extraClass}`}>
      <button
        ref={(node) => { triggerRefs.current[menu] = node; }}
        type="button"
        className={`${styles.navLink} ${styles.disclosureButton} ${selected ? styles.active : ''}`}
        aria-expanded={expanded}
        aria-controls={`${menu}-navigation`}
        onClick={() => setOpenMenu(expanded ? null : menu)}
      >{label}<span className={styles.chevron} aria-hidden="true" /></button>
      <div id={`${menu}-navigation`} className={styles.dropdown} data-open={expanded} aria-hidden={!expanded} inert={!expanded}>
        {children}
      </div>
    </div>;
  }

  return <div className={isPublic ? styles.publicShell : styles.shell} dir={locale === 'ar' ? 'rtl' : 'ltr'}>
    <a className={styles.skip} href="#main">{t.skip}</a>
    <header ref={headerRef} className={styles.header}>
      <div className={styles.headerInner}>
        <Link ref={brandRef} to={isPublic ? paths.S01 : paths.S03} className={styles.brand} onClick={() => setOpenMenu(null)} dir="ltr">
          <span className={styles.brandMark}><Icon name="tree" /></span><span>RegisterGuard</span>
        </Link>
        {isPublic ? <nav className={styles.publicNavigation} aria-label={t.public}>
          {routeLink('S01')}{routeLink('S02')}
          <Link className={styles.navLink} to={paths.S03}>{t.start}</Link>
          {routeLink('S10')}
        </nav> : <nav className={styles.primaryNavigation} aria-label={t.primary}>
          {routeLink('S03')}{routeLink('S04')}
          {disclosure('planning', t.planning, <>{routeLink('S05', styles.menuLink)}{routeLink('S06', styles.menuLink)}</>, planningActive)}
          <span className={styles.wideOnly}>{routeLink('S07')}</span>
          <span className={styles.wideOnly}>{routeLink('S08')}</span>
        </nav>}
        <div className={styles.actions}>
          <ThemeControl locale={locale}/>
          <button type="button" className={styles.language} onClick={() => { setOpenMenu(null); setLocale(locale === 'ar' ? 'en' : 'ar'); }} lang={locale === 'ar' ? 'en' : 'ar'}>
            {locale === 'ar' ? 'English' : 'العربية'}
          </button>
          {!isPublic && disclosure('more', t.more, <>
            <span className={styles.compactOnly}>{routeLink('S07', styles.menuLink)}{routeLink('S08', styles.menuLink)}</span>
            {routeLink('S01', styles.menuLink)}{routeLink('S02', styles.menuLink)}{routeLink('S10', styles.menuLink)}
          </>, moreActive, `${styles.moreDisclosure} ${compactMoreActive && !moreActive ? styles.compactChildActive : ''}`)}
          <button
            ref={(node) => { triggerRefs.current[isPublic ? 'public' : 'mobile'] = node; }}
            type="button"
            className={styles.mobileToggle}
            aria-expanded={openMenu === (isPublic ? 'public' : 'mobile')}
            aria-controls={isPublic ? 'public-navigation' : 'mobile-navigation'}
            onClick={() => setOpenMenu(openMenu === (isPublic ? 'public' : 'mobile') ? null : (isPublic ? 'public' : 'mobile'))}
          ><span className={styles.menuIcon} aria-hidden="true"><span /><span /><span /></span>{t.menu}</button>
        </div>
      </div>
      <nav
        id={isPublic ? 'public-navigation' : 'mobile-navigation'}
        className={styles.mobilePanel}
        aria-label={isPublic ? t.public : t.primary}
        data-open={openMenu === (isPublic ? 'public' : 'mobile')}
        aria-hidden={openMenu !== (isPublic ? 'public' : 'mobile')}
        inert={openMenu !== (isPublic ? 'public' : 'mobile')}
      >
        {isPublic ? <>{routeLink('S01', styles.mobileLink)}{routeLink('S02', styles.mobileLink)}<Link to={paths.S03} className={styles.mobileLink} onClick={() => setOpenMenu(null)}>{t.start}</Link>{routeLink('S10', styles.mobileLink)}</> : <>
          {routeLink('S03', styles.mobileLink)}{routeLink('S04', styles.mobileLink)}
          <span className={styles.mobileGroup}>{t.planning}</span>
          {routeLink('S05', `${styles.mobileLink} ${styles.mobileChild}`)}{routeLink('S06', `${styles.mobileLink} ${styles.mobileChild}`)}
          {routeLink('S07', styles.mobileLink)}{routeLink('S08', styles.mobileLink)}
          <span className={styles.mobileGroup}>{t.more}</span>
          {routeLink('S01', styles.mobileLink)}{routeLink('S02', styles.mobileLink)}{routeLink('S10', styles.mobileLink)}
        </>}
      </nav>
    </header>
    <main id="main" tabIndex={-1} className={`${isPublic ? styles.publicMain : styles.main} ${widePage ? styles.mainWide : ''}`}>
      {import.meta.env.MODE === 'pages' && <p className={styles.demoBanner} role="note">{locale === 'ar'
        ? 'نسخة عرض للمادة: الفهرس والنتائج الثابتة من Core لمدخلات اصطناعية. افحص مقررًا واحدًا دون مقررات مكتملة أو معلومات إضافية. المساعد الذكي مغلق، ولا يوجد تسجيل رسمي.'
        : 'Course demo: catalog and saved Core results for synthetic input. Check one course with no completed courses or extra facts. AI Advisor is closed; this is not official registration.'}</p>}
      <Outlet />
      {!isPublic && <p className={styles.catalogContext}>{t.catalog}</p>}
    </main>
  </div>;
}
