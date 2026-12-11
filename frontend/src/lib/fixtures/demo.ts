import type { DemoData } from '../contracts';

export const demoData: DemoData = {
  courses: [
    { course_id: '0001001', name: { en: 'Foundations of AI', ar: 'أساسيات الذكاء الاصطناعي' }, prerequisite_ids: [] },
    { course_id: '0001002', name: { en: 'Programming methods', ar: 'أساليب البرمجة' }, prerequisite_ids: ['0001001'] },
    { course_id: '0002001', name: { en: 'Machine learning', ar: 'تعلم الآلة' }, prerequisite_ids: ['0001002'] },
    { course_id: '0002002', name: { en: 'Data analysis', ar: 'تحليل البيانات' }, prerequisite_ids: ['0001001'] },
  ],
  initial_selection: { completed: ['0001001'], desired: ['0002001'] },
  // Fixed synthetic examples for display only. No course status is calculated in the browser.
  example_result: {
    checks: [
      { course_id: '0002001', status: 'needs_review', reason: 'DEMO: prerequisite information requires review.', missing_prerequisites: ['0001002'] },
      { course_id: '0001002', status: 'eligible', reason: 'DEMO: example status supplied by a fixed fixture.', missing_prerequisites: [] },
      { course_id: '0002002', status: 'ineligible', reason: 'DEMO: example unmet prerequisite supplied by a fixed fixture.', missing_prerequisites: ['0001001'] },
      { course_id: '0001001', status: 'already_completed', reason: 'DEMO: example completed status supplied by a fixed fixture.', missing_prerequisites: [] },
    ],
    alternatives: [],
    safe_warnings: ['Synthetic display fixture only.'],
    data_mode: 'DEMO',
  },
};
