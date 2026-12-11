import { Link, NavLink, Outlet } from 'react-router-dom';
import { useAppState } from '../../app/state/AppState';
import { screenRoutes } from '../../app/router/routes';
import { Icon } from '../ui/Icon';
import styles from './AppShell.module.css';

const labels = {
  en: ['Home','How it works','Overview','Course tree','Completed courses','Planner','Results','Ask RegisterGuard','Course details','About & limitations'],
  ar: ['الرئيسية','طريقة الاستخدام','نظرة عامة','شجرة المقررات','المقررات المكتملة','المخطط','النتائج','اسأل RegisterGuard','تفاصيل المقرر','حول الأداة وحدودها'],
};
const icons = ['overview','book','overview','tree','courses','courses','check','help','info','info'] as const;

export function AppShell() {
  const { locale, setLocale } = useAppState();
  const rtl = locale === 'ar';
  return <div className={styles.shell} dir={rtl ? 'rtl' : 'ltr'}>
    <a className={styles.skip} href="#main">{rtl ? 'تجاوز إلى المحتوى' : 'Skip to content'}</a>
    <aside className={styles.sidebar} aria-label={rtl ? 'التنقل الرئيسي' : 'Primary navigation'}>
      <Link to="/workspace" className={styles.brand}><span className={styles.brandMark} aria-hidden="true"><Icon name="tree"/></span><span>RegisterGuard<small>{rtl ? 'تخطيط أكاديمي' : 'Academic planning'}</small></span></Link>
      <div className={styles.rule}/><p className={styles.groupLabel}>{rtl ? 'مساحة العمل' : 'WORKSPACE'}</p>
      <nav className={styles.navigation}>
        {screenRoutes.map((route, index) => <NavLink key={route.id} to={route.path} end={route.path === '/'} className={({isActive})=>`${styles.navItem} ${isActive?styles.active:''}`} aria-current={undefined}>
          <Icon name={icons[index]}/><span>{labels[locale][index]}</span><small>{route.id}</small>
        </NavLink>)}
      </nav>
      <div className={styles.sidebarFooter}><span className={styles.demoDot}/><span>DEMO</span><span>{rtl ? 'بيانات اصطناعية' : 'Synthetic data'}</span></div>
    </aside>
    <div className={styles.column}>
      <header className={styles.topbar}><div className={styles.context}>{rtl?'مساعد تخطيط المقررات':'Academic planning aid'}<span className={styles.demoTag}>DEMO</span></div>
        <button type="button" className={styles.language} onClick={()=>setLocale(rtl?'en':'ar')} lang={rtl?'en':'ar'}>{rtl?'English':'العربية'}</button>
      </header>
      <main id="main" className={styles.main}><Outlet/></main>
    </div>
  </div>;
}
