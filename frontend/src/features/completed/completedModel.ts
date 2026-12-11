import type { CatalogCourse, Locale } from '../../lib/contracts';
import { courseName } from '../course-tree/courseTreeModel';

export type CompletedSort = 'name' | 'id' | 'category';

export function sortCourses(courses: CatalogCourse[], sortBy: CompletedSort, locale: Locale) {
  return [...courses].sort((left, right) => {
    if (sortBy === 'id') return left.course_id.localeCompare(right.course_id);
    if (sortBy === 'category') return left.category.localeCompare(right.category) || left.course_id.localeCompare(right.course_id);
    return courseName(left, locale).localeCompare(courseName(right, locale), locale) || left.course_id.localeCompare(right.course_id);
  });
}
