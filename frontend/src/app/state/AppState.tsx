import { useCallback, useEffect, useMemo, useState, type PropsWithChildren } from 'react';
import type {
  BrowserAuditResult,
  CatalogResponse,
  CourseSelection,
  EligibilityRequest,
  Locale,
} from '../../lib/contracts';
import { apiClient } from '../../lib/apiClient';
import { AppStateContext, type AppStateValue } from './AppStateContext';

export function AppStateProvider({ children }: PropsWithChildren) {
  const [locale, setLocale] = useState<Locale>('en');
  useEffect(() => {
    document.documentElement.lang = locale;
    document.documentElement.dir = locale === 'ar' ? 'rtl' : 'ltr';
  }, [locale]);
  const [selection, setSelection] = useState<CourseSelection>({ completed: [], desired: [] });
  const [catalog, setCatalog] = useState<CatalogResponse | null>(null);
  const [catalogError, setCatalogError] = useState<string | null>(null);
  const [catalogLoading, setCatalogLoading] = useState(true);
  const [auditResult, setAuditResult] = useState<BrowserAuditResult | null>(null);
  const [eligibilityError, setEligibilityError] = useState<string | null>(null);
  const [eligibilityLoading, setEligibilityLoading] = useState(false);
  const reloadCatalog = useCallback(async () => {
    setCatalogLoading(true);
    setCatalogError(null);
    try {
      setCatalog(await apiClient.getCatalog());
    } catch (error) {
      setCatalogError(error instanceof Error ? error.message : 'Course catalog is unavailable.');
    } finally {
      setCatalogLoading(false);
    }
  }, []);
  useEffect(() => {
    let active = true;
    apiClient.getCatalog().then((response) => {
      if (active) setCatalog(response);
    }).catch((error: unknown) => {
      if (active) setCatalogError(error instanceof Error ? error.message : 'Course catalog is unavailable.');
    }).finally(() => {
      if (active) setCatalogLoading(false);
    });
    return () => { active = false; };
  }, []);
  const checkEligibility = useCallback(async (request: EligibilityRequest) => {
    setEligibilityLoading(true);
    setEligibilityError(null);
    setAuditResult(null);
    try {
      const result = await apiClient.checkEligibility(request);
      setAuditResult(result);
      return result;
    } catch (error) {
      setEligibilityError(error instanceof Error ? error.message : 'The eligibility service is unavailable.');
      return null;
    } finally {
      setEligibilityLoading(false);
    }
  }, []);
  const clearEligibility = useCallback(() => {
    setAuditResult(null);
    setEligibilityError(null);
  }, []);
  const value = useMemo<AppStateValue>(() => ({
    locale,
    setLocale,
    selection,
    catalog,
    catalogError,
    catalogLoading,
    reloadCatalog,
    auditResult,
    eligibilityError,
    eligibilityLoading,
    checkEligibility,
    clearEligibility,
    toggleDesired(courseId) {
      setSelection((current) => ({
        ...current,
        desired: current.desired.includes(courseId)
          ? current.desired.filter((id) => id !== courseId)
          : [...current.desired, courseId],
      }));
    },
  }), [locale, selection, catalog, catalogError, catalogLoading, reloadCatalog,
    auditResult, eligibilityError, eligibilityLoading, checkEligibility, clearEligibility]);
  return <AppStateContext.Provider value={value}>{children}</AppStateContext.Provider>;
}
