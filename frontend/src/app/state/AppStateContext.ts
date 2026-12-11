import { createContext } from 'react';
import type {
  BrowserAuditResult,
  CatalogResponse,
  CourseSelection,
  EligibilityRequest,
  Locale,
} from '../../lib/contracts';

export interface AppStateValue {
  locale: Locale;
  setLocale: (locale: Locale) => void;
  selection: CourseSelection;
  catalog: CatalogResponse | null;
  catalogError: string | null;
  catalogLoading: boolean;
  reloadCatalog: () => Promise<void>;
  auditResult: BrowserAuditResult | null;
  eligibilityError: string | null;
  eligibilityLoading: boolean;
  checkEligibility: (request: EligibilityRequest) => Promise<BrowserAuditResult | null>;
  clearEligibility: () => void;
  toggleDesired: (courseId: string) => void;
}

export const AppStateContext = createContext<AppStateValue | null>(null);
