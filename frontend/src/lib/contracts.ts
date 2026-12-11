export type Locale = 'en' | 'ar';
export type CourseStatus =
  | 'eligible'
  | 'ineligible'
  | 'already_completed'
  | 'needs_review';

export interface CatalogCourse {
  course_id: string;
  name_ar: string;
  name_en?: string | null;
  credits: number | null;
  category: string;
  review_status: 'verified' | 'needs_review';
  prerequisite_review_status: 'verified' | 'needs_review';
  prerequisite_coverage_complete: boolean;
  prerequisite_ids: string[];
}

export interface CatalogResponse {
  courses: CatalogCourse[];
  catalog_count: number;
  data_source: 'project_reviewed_pilot';
  advisory_notice: string;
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
  unmet_conditions?: Array<{ code: string; status: 'failed' | 'unknown'; reason: string }>;
}

export interface Alternative {
  course_id: string;
  reason: string;
}

export interface BrowserAuditResult {
  checks: CourseCheck[];
  alternatives: Alternative[];
  answer?: string;
  advisory_notice: string;
  data_source: 'project_reviewed_pilot';
}

export interface AcademicContext {
  completed_passed_credit_hours?: number;
  department_approvals?: Record<string, 'yes' | 'no' | 'unknown'>;
  is_final_semester?: 'yes' | 'no' | 'unknown';
  placement_exam_scores?: Record<string, number | null>;
  exempted_course_ids?: string[];
}

export interface AcademicRecordState {
  status: 'unknown' | 'user_entered';
  context: AcademicContext;
}

export interface EligibilityRequest {
  completed_course_ids: string[];
  desired_course_ids: string[];
  message: string;
  academic_context?: AcademicContext;
}
