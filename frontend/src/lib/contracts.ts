export type Locale = 'en' | 'ar';
export type DataMode = 'DEMO' | 'LIVE';
export type CourseStatus =
  | 'eligible'
  | 'ineligible'
  | 'already_completed'
  | 'needs_review';

export interface CourseSummary {
  course_id: string;
  name: Record<Locale, string>;
  prerequisite_ids: string[];
}

export interface CourseSelection {
  completed: string[];
  desired: string[];
}

export interface CourseCheck {
  course_id: string;
  status: CourseStatus;
  reason: string;
  missing_prerequisites: string[];
  unmet_conditions?: string[];
}

export interface Alternative {
  course_id: string;
  reason: string;
}

export interface BrowserAuditResult {
  checks: CourseCheck[];
  alternatives: Alternative[];
  answer?: string;
  safe_warnings: string[];
  data_mode: DataMode;
}

export interface DemoData {
  courses: CourseSummary[];
  initial_selection: CourseSelection;
  example_result: BrowserAuditResult;
}
