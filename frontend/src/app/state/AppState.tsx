import { createContext, useContext, useEffect, useMemo, useState, type PropsWithChildren } from 'react';
import type { CourseSelection, Locale } from '../../lib/contracts';
import { demoData } from '../../lib/fixtures/demo';

interface AppStateValue {
  locale: Locale;
  setLocale: (locale: Locale) => void;
  selection: CourseSelection;
  toggleDesired: (courseId: string) => void;
}

const AppState = createContext<AppStateValue | null>(null);

export function AppStateProvider({ children }: PropsWithChildren) {
  const [locale, setLocale] = useState<Locale>('en');
  useEffect(() => {
    document.documentElement.lang = locale;
    document.documentElement.dir = locale === 'ar' ? 'rtl' : 'ltr';
  }, [locale]);
  const [selection, setSelection] = useState<CourseSelection>(() => structuredClone(demoData.initial_selection));
  const value = useMemo<AppStateValue>(() => ({
    locale,
    setLocale,
    selection,
    toggleDesired(courseId) {
      setSelection((current) => ({
        ...current,
        desired: current.desired.includes(courseId)
          ? current.desired.filter((id) => id !== courseId)
          : [...current.desired, courseId],
      }));
    },
  }), [locale, selection]);
  return <AppState.Provider value={value}>{children}</AppState.Provider>;
}

export function useAppState() {
  const value = useContext(AppState);
  if (!value) throw new Error('useAppState must be used inside AppStateProvider');
  return value;
}
