import { useState } from 'react';
import { Icon } from '../ui/Icon';
import styles from './ThemeControl.module.css';

type Preference = 'light' | 'dark' | 'system';

const storageKey = 'registerguard.theme';
const copy = {
  en: { label: 'Appearance', light: 'Light', dark: 'Dark', system: 'System' },
  ar: { label: 'المظهر', light: 'فاتح', dark: 'داكن', system: 'حسب النظام' },
} as const;

function initialPreference(): Preference {
  const theme = document.documentElement.dataset.theme;
  return theme === 'light' || theme === 'dark' ? theme : 'system';
}

export function ThemeControl({ locale }: { locale: 'en' | 'ar' }) {
  const [preference, setPreference] = useState<Preference>(initialPreference);
  const labels = copy[locale];

  function changePreference(next: Preference) {
    setPreference(next);
    if (next === 'system') delete document.documentElement.dataset.theme;
    else document.documentElement.dataset.theme = next;
    try {
      if (next === 'system') localStorage.removeItem(storageKey);
      else localStorage.setItem(storageKey, next);
    } catch {
      // The current tab still applies the chosen theme.
    }
  }

  return <label className={styles.control}>
    <Icon name="sun" className={styles.sun}/>
    <Icon name="moon" className={styles.moon}/>
    <select aria-label={labels.label} value={preference} onChange={(event) => {
      const value = event.target.value;
      if (value === 'light' || value === 'dark' || value === 'system') changePreference(value);
    }}>
      <option value="system">{labels.system}</option>
      <option value="light">{labels.light}</option>
      <option value="dark">{labels.dark}</option>
    </select>
  </label>;
}
