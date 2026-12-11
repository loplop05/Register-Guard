import { createContext } from 'react';
import type {
  BrowserAuditResult,
  CatalogResponse,
  AcademicContext,
  AcademicRecordState,
  CourseSelection,
  Locale,
} from '../../lib/contracts';

export interface AppStateValue {
  locale: Locale;
  setLocale: (locale: Locale) => void;
  selection: CourseSelection;
  selectionRevision: number;
  academicRecord: AcademicRecordState;
  setAcademicContext: (context: AcademicContext | null) => void;
  addCompletedCourse: (courseId: string) => void;
  removeCompletedCourse: (courseId: string) => void;
  setCompletedCourses: (courseIds: string[]) => void;
  isAuditResultFresh: boolean;
  catalog: CatalogResponse | null;
  catalogError: string | null;
  catalogLoading: boolean;
  reloadCatalog: () => Promise<void>;
  auditResult: BrowserAuditResult | null;
  eligibilityError: string | null;
  eligibilityLoading: boolean;
  checkEligibility: (message?: string) => Promise<BrowserAuditResult | null>;
  clearEligibility: () => void;
  toggleDesired: (courseId: string) => void;
}

export const AppStateContext = createContext<AppStateValue | null>(null);
