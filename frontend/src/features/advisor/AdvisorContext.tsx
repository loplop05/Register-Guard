import type { AdvisorStudentPlan } from '../../lib/advisorGateway';
import type { CatalogCourse, Locale } from '../../lib/contracts';
import styles from './Advisor.module.css';

const copy = {
  en: {
    course: 'Selected course', none: 'No selected course', share: 'Share my current plan with the Advisor',
    help: 'Share to ask about your own plan. Changing the shared inputs or course starts a new conversation.',
    summary: 'Review shared information', completed: 'Completed', desired: 'Desired', unknown: 'Unknown',
    hours: 'Passed credits', final: 'Final semester', exams: 'Placement scores', approvals: 'Department approvals', exemptions: 'Exemptions',
    on: 'Personalized · self-reported plan', off: 'General · plan is private',
  },
  ar: {
    course: 'المقرر المحدد', none: 'دون مقرر محدد', share: 'مشاركة خطتي الحالية مع المساعد',
    help: 'شارك الخطة للسؤال عن وضعك الدراسي. يؤدي تغيير المدخلات المشتركة أو المقرر إلى بدء محادثة جديدة.',
    summary: 'عرض البيانات المشتركة', completed: 'المقررات المكتملة', desired: 'المقررات المرغوبة', unknown: 'غير معروف',
    hours: 'الساعات الناجحة', final: 'الفصل الأخير', exams: 'علامات المستوى', approvals: 'موافقات القسم', exemptions: 'الإعفاءات',
    on: 'مخصص · بيانات صرّحت بها', off: 'عام · الخطة خاصة',
  },
};

export function AdvisorContext({ locale, courses, courseId, onCourseChange, plan, onSharePlan }: {
  locale: Locale;
  courses: CatalogCourse[];
  courseId: string;
  onCourseChange: (id: string) => void;
  plan: AdvisorStudentPlan | undefined;
  onSharePlan: (share: boolean) => void;
}) {
  const t = copy[locale];
  const facts = plan?.academic_context;
  const triState = { yes: locale === 'ar' ? 'نعم' : 'Yes', no: locale === 'ar' ? 'لا' : 'No', unknown: t.unknown };
  function pairs(values?: Record<string, string | number | null>) {
    return Object.entries(values ?? {}).map(([key, value]) => {
      const shown = value === 'yes' || value === 'no' || value === 'unknown' ? triState[value] : value ?? t.unknown;
      return `${key} · ${shown}`;
    }).join(', ') || t.unknown;
  }
  return <fieldset className={styles.context}>
    <legend>{plan ? t.on : t.off}</legend>
    <label>{t.course}
      <select value={courseId} onChange={event => onCourseChange(event.target.value)}>
        <option value="">{t.none}</option>
        {courses.map(course => <option key={course.course_id} value={course.course_id}>
          {course.course_id} · {locale === 'ar' ? course.name_ar : course.name_en || course.name_ar}
        </option>)}
      </select>
    </label>
    <label><input type="checkbox" checked={!!plan} onChange={event => onSharePlan(event.target.checked)}/>{t.share}</label>
    <p>{t.help}</p>
    {plan && <details><summary>{t.summary}</summary><dl>
      <dt>{t.completed}</dt><dd><bdi>{plan.completed_course_ids.join(', ') || '—'}</bdi></dd>
      <dt>{t.desired}</dt><dd><bdi>{plan.desired_course_ids.join(', ') || '—'}</bdi></dd>
      <dt>{t.hours}</dt><dd>{facts?.completed_passed_credit_hours ?? t.unknown}</dd>
      <dt>{t.final}</dt><dd>{triState[facts?.is_final_semester ?? 'unknown']}</dd>
      <dt>{t.exams}</dt><dd><bdi>{pairs(facts?.placement_exam_scores)}</bdi></dd>
      <dt>{t.approvals}</dt><dd><bdi>{pairs(facts?.department_approvals)}</bdi></dd>
      <dt>{t.exemptions}</dt><dd><bdi>{facts?.exempted_course_ids?.join(', ') || '—'}</bdi></dd>
    </dl></details>}
  </fieldset>;
}
