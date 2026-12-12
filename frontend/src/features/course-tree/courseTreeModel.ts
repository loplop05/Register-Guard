import type { CatalogCourse, Locale } from '../../lib/contracts';
import * as dagre from 'dagre';
import { MarkerType } from '@xyflow/react';

export const COURSE_NODE_WIDTH = 228;
export const COURSE_NODE_HEIGHT = 132;

export function courseName(course: CatalogCourse, locale: Locale) {
  return locale === 'ar' || !course.name_en ? course.name_ar : course.name_en;
}

export function prerequisiteCoverageLabel(locale: Locale) {
  return locale === 'ar' ? 'تغطية المتطلبات تحتاج مراجعة' : 'Prerequisite coverage needs review';
}

export function filterCourses(
  courses: CatalogCourse[],
  query: string,
  category: string,
): CatalogCourse[] {
  const text = query.trim().toLocaleLowerCase();
  return courses.filter((course) => {
    const matchesCategory = category === 'all' || course.category === category;
    const matchesText = !text
      || course.course_id.toLocaleLowerCase().includes(text)
      || course.name_ar.toLocaleLowerCase().includes(text)
      || course.name_en?.toLocaleLowerCase().includes(text);
    return matchesCategory && matchesText;
  });
}

export function buildCourseEdges(courses: CatalogCourse[]) {
  const visibleIds = new Set(courses.map((course) => course.course_id));
  return courses.flatMap((course) => course.prerequisite_ids
    .filter((prerequisiteId) => visibleIds.has(prerequisiteId))
    .map((prerequisiteId) => ({
      id: `${prerequisiteId}-${course.course_id}`,
      source: prerequisiteId,
      target: course.course_id,
      type: 'smoothstep' as const,
      ariaLabel: `${prerequisiteId} prerequisite for ${course.course_id}`,
      markerEnd: { type: MarkerType.ArrowClosed, width: 16, height: 16 },
    })));
}

export function getCourseConnections(courseId: string, courses: CatalogCourse[]) {
  const course = courses.find((item) => item.course_id === courseId);
  const prerequisites = course?.prerequisite_ids ?? [];
  const dependents = courses
    .filter((item) => item.prerequisite_ids.includes(courseId))
    .map((item) => item.course_id);
  return { prerequisites, dependents };
}

export function layoutCourses(courses: CatalogCourse[]) {
  const graph = new dagre.graphlib.Graph().setDefaultEdgeLabel(() => ({}));
  graph.setGraph({ rankdir: 'LR', nodesep: 24, ranksep: 72, marginx: 20, marginy: 20 });
  courses.forEach((course) => graph.setNode(course.course_id, { width: COURSE_NODE_WIDTH, height: COURSE_NODE_HEIGHT }));
  buildCourseEdges(courses).forEach((edge) => graph.setEdge(edge.source, edge.target));
  dagre.layout(graph);
  return courses.map((course) => {
    const position = graph.node(course.course_id);
    return {
      id: course.course_id,
      position: {
        x: position.x - COURSE_NODE_WIDTH / 2,
        y: position.y - COURSE_NODE_HEIGHT / 2,
      },
    };
  });
}
