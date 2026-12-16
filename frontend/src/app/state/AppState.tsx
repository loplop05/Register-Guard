import {
  useCallback,
  useEffect,
  useMemo,
  useRef,
  useState,
  type PropsWithChildren,
} from 'react';
import type {
  AcademicContext,
  AcademicRecordState,
  BrowserAuditResult,
  CatalogResponse,
  CourseSelection,
  Locale,
} from '../../lib/contracts';
import { apiClient } from '../../lib/apiClient';
import { validateAuditResult } from '../../lib/validateAuditResult';
import { AppStateContext, type AppStateValue } from './AppStateContext';

const COURSE_ID_PATTERN = /^[0-9]{7}$/;

function cleanCourseIds(courseIds: string[]): string[] {
  return [...new Set(courseIds.filter((courseId) => COURSE_ID_PATTERN.test(courseId)))];
}

export function AppStateProvider({ children }: PropsWithChildren) {
  const [locale, setLocale] = useState<Locale>('en');
  useEffect(() => {
    document.documentElement.lang = locale;
    document.documentElement.dir = locale === 'ar' ? 'rtl' : 'ltr';
  }, [locale]);

  const [selection, setSelection] = useState<CourseSelection>({ completed: [], desired: [] });
  const [selectionRevision, setSelectionRevision] = useState(0);
  const revisionRef = useRef(0);
  const requestIdRef = useRef(0);
  const [academicRecord, setAcademicRecord] = useState<AcademicRecordState>({
    status: 'unknown',
    context: {},
  });
  const [catalog, setCatalog] = useState<CatalogResponse | null>(null);
  const [catalogError, setCatalogError] = useState<string | null>(null);
  const [catalogLoading, setCatalogLoading] = useState(true);
  const [auditResult, setAuditResult] = useState<BrowserAuditResult | null>(null);
  const [auditResultRevision, setAuditResultRevision] = useState<number | null>(null);
  const [eligibilityError, setEligibilityError] = useState<string | null>(null);
  const [eligibilityLoading, setEligibilityLoading] = useState(false);

  const markInputsChanged = useCallback(() => {
    revisionRef.current += 1;
    requestIdRef.current += 1;
    setEligibilityLoading(false);
    setSelectionRevision(revisionRef.current);
  }, []);

  const updateSelection = useCallback((update: (current: CourseSelection) => CourseSelection) => {
    markInputsChanged();
    setSelection(update);
  }, [markInputsChanged]);

  const reloadCatalog = useCallback(async () => {
    setCatalogLoading(true);
    setCatalogError(null);
    try {
      setCatalog(await apiClient.getCatalog());
      markInputsChanged();
    } catch (error) {
      setCatalogError(error instanceof Error ? error.message : 'Course catalog is unavailable.');
    } finally {
      setCatalogLoading(false);
    }
  }, [markInputsChanged]);

  useEffect(() => {
    let active = true;
    apiClient.getCatalog().then((response) => {
      if (active) {
        setCatalog(response);
        markInputsChanged();
      }
    }).catch((error: unknown) => {
      if (active) setCatalogError(error instanceof Error ? error.message : 'Course catalog is unavailable.');
    }).finally(() => {
      if (active) setCatalogLoading(false);
    });
    return () => { active = false; };
  }, [markInputsChanged]);

  const addCompletedCourse = useCallback((courseId: string) => {
    if (!COURSE_ID_PATTERN.test(courseId)) return;
    updateSelection((current) => ({
      completed: cleanCourseIds([...current.completed, courseId]),
      desired: current.desired.filter((id) => id !== courseId),
    }));
  }, [updateSelection]);

  const removeCompletedCourse = useCallback((courseId: string) => {
    updateSelection((current) => ({
      ...current,
      completed: current.completed.filter((id) => id !== courseId),
    }));
  }, [updateSelection]);

  const setCompletedCourses = useCallback((courseIds: string[]) => {
    const completed = cleanCourseIds(courseIds);
    updateSelection((current) => ({
      completed,
      desired: current.desired.filter((id) => !completed.includes(id)),
    }));
  }, [updateSelection]);

  const toggleDesired = useCallback((courseId: string) => {
    if (!COURSE_ID_PATTERN.test(courseId)) return;
    updateSelection((current) => {
      const desired = current.desired.includes(courseId)
        ? current.desired.filter((id) => id !== courseId)
        : [...current.desired, courseId];
      return {
        completed: desired.includes(courseId)
          ? current.completed.filter((id) => id !== courseId)
          : current.completed,
        desired,
      };
    });
  }, [updateSelection]);

  const setAcademicContext = useCallback((context: AcademicContext | null) => {
    markInputsChanged();
    setAcademicRecord({
      status: context === null ? 'unknown' : 'user_entered',
      context: context ?? {},
    });
  }, [markInputsChanged]);

  const checkEligibility = useCallback(async (message = '') => {
    const requestRevision = revisionRef.current;
    const requestId = ++requestIdRef.current;
    setEligibilityLoading(true);
    setEligibilityError(null);
    setAuditResult(null);
    setAuditResultRevision(null);
    try {
      const result = await apiClient.checkEligibility({
        completed_course_ids: selection.completed,
        desired_course_ids: selection.desired,
        message,
        ...(academicRecord.status === 'user_entered'
          ? { academic_context: academicRecord.context }
          : {}),
      });
      if (revisionRef.current !== requestRevision || requestIdRef.current !== requestId) return null;
      if (!validateAuditResult(result, selection.desired)) {
        throw new Error('The eligibility service returned an incomplete result. Please retry.');
      }
      setAuditResult(result);
      setAuditResultRevision(requestRevision);
      return result;
    } catch (error) {
      if (requestIdRef.current === requestId) {
        setEligibilityError(error instanceof Error ? error.message : 'The eligibility service is unavailable.');
      }
      return null;
    } finally {
      if (requestIdRef.current === requestId) setEligibilityLoading(false);
    }
  }, [selection, academicRecord]);

  const clearEligibility = useCallback(() => {
    requestIdRef.current += 1;
    setAuditResult(null);
    setAuditResultRevision(null);
    setEligibilityError(null);
    setEligibilityLoading(false);
  }, []);

  const isAuditResultFresh = auditResult !== null && auditResultRevision === selectionRevision;
  const value = useMemo<AppStateValue>(() => ({
    locale,
    setLocale,
    selection,
    selectionRevision,
    academicRecord,
    setAcademicContext,
    addCompletedCourse,
    removeCompletedCourse,
    setCompletedCourses,
    isAuditResultFresh,
    catalog,
    catalogError,
    catalogLoading,
    reloadCatalog,
    auditResult,
    eligibilityError,
    eligibilityLoading,
    checkEligibility,
    clearEligibility,
    toggleDesired,
  }), [locale, selection, selectionRevision, academicRecord, setAcademicContext,
    addCompletedCourse, removeCompletedCourse, setCompletedCourses, isAuditResultFresh,
    catalog, catalogError, catalogLoading, reloadCatalog, auditResult,
    eligibilityError, eligibilityLoading, checkEligibility, clearEligibility, toggleDesired]);

  return <AppStateContext.Provider value={value}>{children}</AppStateContext.Provider>;
}
