import type { CatalogCourse, Locale } from '../../lib/contracts';
import * as dagre from 'dagre';
import { MarkerType } from '@xyflow/react';

export const COURSE_NODE_WIDTH = 140;
export const COURSE_NODE_HEIGHT = 92;

export const STUDY_PLAN_CATEGORIES = new Set([
  'college_required',
  'major_required',
  'major_family_required',
  'supporting_required',
  'major_elective',
  'remedial',
]);

export function partitionCourses(courses: CatalogCourse[]) {
  const studyPlan: CatalogCourse[] = [];
  const universityRequired: CatalogCourse[] = [];
  const universityElective: CatalogCourse[] = [];
  const unclassified: CatalogCourse[] = [];

  courses.forEach((course) => {
    if (STUDY_PLAN_CATEGORIES.has(course.category)) studyPlan.push(course);
    else if (course.category === 'university_required') universityRequired.push(course);
    else if (course.category === 'university_elective') universityElective.push(course);
    else unclassified.push(course);
  });

  return { studyPlan, universityRequired, universityElective, universityCourses: [...universityRequired, ...universityElective], unclassified };
}

export function courseView(category: string): 'study' | 'university' | null {
  if (STUDY_PLAN_CATEGORIES.has(category)) return 'study';
  if (category === 'university_required' || category === 'university_elective') return 'university';
  return null;
}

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

export function groupCourseComponents(courses: CatalogCourse[], catalog: CatalogCourse[]) {
  const included = new Set(courses.map((course) => course.course_id));
  const adjacency = new Map(catalog.map((course) => [course.course_id, new Set<string>()]));
  catalog.forEach((course) => course.prerequisite_ids.forEach((id) => {
    if (!adjacency.has(id)) return;
    adjacency.get(course.course_id)?.add(id);
    adjacency.get(id)?.add(course.course_id);
  }));

  const visited = new Set<string>();
  const connected: CatalogCourse[][] = [];
  const unlinked: CatalogCourse[] = [];
  const byId = new Map(catalog.map((course) => [course.course_id, course]));
  for (const course of courses) {
    if (visited.has(course.course_id)) continue;
    const stack = [course.course_id];
    const component: CatalogCourse[] = [];
    while (stack.length) {
      const id = stack.pop() as string;
      if (visited.has(id)) continue;
      visited.add(id);
      if (included.has(id)) component.push(byId.get(id) as CatalogCourse);
      adjacency.get(id)?.forEach((related) => { if (!visited.has(related)) stack.push(related); });
    }
    if (component.length === 0) continue;
    component.sort((a, b) => a.course_id.localeCompare(b.course_id));
    if (adjacency.get(course.course_id)?.size) connected.push(component);
    else unlinked.push(...component);
  }
  connected.sort((a, b) => b.length - a.length || a[0].course_id.localeCompare(b[0].course_id));
  return { connected, unlinked };
}

const categoryOrder = ['college_required', 'supporting_required', 'major_family_required', 'major_required', 'major_elective', 'remedial'];

function compareCourseCategory(first: CatalogCourse, second: CatalogCourse) {
  const difference = categoryOrder.indexOf(first.category) - categoryOrder.indexOf(second.category);
  return (difference || first.course_id.localeCompare(second.course_id));
}

export function layoutCourses(courses: CatalogCourse[], locale: Locale = 'en') {
  const byId = new Map(courses.map((course) => [course.course_id, course]));
  const edges = buildCourseEdges(courses);
  const prerequisiteIds = new Map(courses.map((course) => [course.course_id, [] as string[]]));
  const dependentIds = new Map(courses.map((course) => [course.course_id, [] as string[]]));
  edges.forEach(({ source, target }) => {
    prerequisiteIds.get(target)?.push(source);
    dependentIds.get(source)?.push(target);
  });

  const remainingPrerequisites = new Map([...prerequisiteIds].map(([id, ids]) => [id, ids.length]));
  const ranks = new Map(courses.map((course) => [course.course_id, 0]));
  const queue = courses.filter((course) => remainingPrerequisites.get(course.course_id) === 0).sort(compareCourseCategory).map((course) => course.course_id);
  const topologicalOrder: string[] = [];
  while (queue.length > 0) {
    const id = queue.shift() as string;
    topologicalOrder.push(id);
    for (const dependentId of dependentIds.get(id) ?? []) {
      ranks.set(dependentId, Math.max(ranks.get(dependentId) ?? 0, (ranks.get(id) ?? 0) + 1));
      remainingPrerequisites.set(dependentId, (remainingPrerequisites.get(dependentId) ?? 0) - 1);
      if (remainingPrerequisites.get(dependentId) === 0) queue.push(dependentId);
    }
  }

  if (topologicalOrder.length !== courses.length) {
    const graph = new dagre.graphlib.Graph().setDefaultEdgeLabel(() => ({}));
    graph.setGraph({ rankdir: 'LR', nodesep: 12, ranksep: 34, marginx: 18, marginy: 18 });
    courses.forEach((course) => graph.setNode(course.course_id, { width: COURSE_NODE_WIDTH, height: COURSE_NODE_HEIGHT }));
    edges.forEach((edge) => graph.setEdge(edge.source, edge.target));
    dagre.layout(graph);
    return courses.map((course) => {
      const position = graph.node(course.course_id);
      return { id: course.course_id, position: { x: position.x - COURSE_NODE_WIDTH / 2, y: position.y - COURSE_NODE_HEIGHT / 2 } };
    });
  }

  const maxRank = Math.max(0, ...ranks.values());
  const layers = Array.from({ length: maxRank + 1 }, () => [] as string[]);
  topologicalOrder.forEach((id) => layers[ranks.get(id) ?? 0].push(id));
  const indexInLayer = (id: string, rank: number) => layers[rank]?.indexOf(id) ?? 0;
  const isolated = (id: string) => (prerequisiteIds.get(id)?.length ?? 0) === 0 && (dependentIds.get(id)?.length ?? 0) === 0;

  for (let pass = 0; pass < 4; pass += 1) {
    for (let rank = 1; rank <= maxRank; rank += 1) {
      layers[rank].sort((first, second) => {
        const firstParents = prerequisiteIds.get(first) ?? [];
        const secondParents = prerequisiteIds.get(second) ?? [];
        const firstBarycenter = firstParents.reduce((sum, id) => sum + indexInLayer(id, rank - 1), 0) / Math.max(1, firstParents.length);
        const secondBarycenter = secondParents.reduce((sum, id) => sum + indexInLayer(id, rank - 1), 0) / Math.max(1, secondParents.length);
        return firstBarycenter - secondBarycenter || compareCourseCategory(byId.get(first) as CatalogCourse, byId.get(second) as CatalogCourse);
      });
    }
    for (let rank = maxRank - 1; rank >= 0; rank -= 1) {
      layers[rank].sort((first, second) => {
        if (rank === 0 && isolated(first) !== isolated(second)) return isolated(first) ? -1 : 1;
        const firstChildren = dependentIds.get(first) ?? [];
        const secondChildren = dependentIds.get(second) ?? [];
        const firstBarycenter = firstChildren.reduce((sum, id) => sum + indexInLayer(id, rank + 1), 0) / Math.max(1, firstChildren.length);
        const secondBarycenter = secondChildren.reduce((sum, id) => sum + indexInLayer(id, rank + 1), 0) / Math.max(1, secondChildren.length);
        return firstBarycenter - secondBarycenter || compareCourseCategory(byId.get(first) as CatalogCourse, byId.get(second) as CatalogCourse);
      });
    }
  }

  const rankGap = 12;
  const nodeGap = 8;
  const rankStep = COURSE_NODE_WIDTH + rankGap;
  const rightmostX = 18 + maxRank * rankStep;
  return courses.map((course) => {
    const rank = ranks.get(course.course_id) ?? 0;
    const index = indexInLayer(course.course_id, rank);
    return {
      id: course.course_id,
      position: {
        x: locale === 'ar' ? rightmostX - rank * rankStep : 18 + rank * rankStep,
        y: 18 + index * (COURSE_NODE_HEIGHT + nodeGap),
      },
    };
  });
}
