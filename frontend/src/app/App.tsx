import { useEffect, useMemo, useState } from 'react';
import { Navigate, Route, Routes, useLocation } from 'react-router-dom';
import { AppShell } from '../components/layout/AppShell';
import { About } from '../features/about/About';
import { Advisor } from '../features/advisor/Advisor';
import { CompletedCoursesPage } from '../features/completed/CompletedCourses';
import { CourseDetailsPage } from '../features/course-details/CourseDetails';
import { CourseTreePage } from '../features/course-tree/CourseTree';
import { Landing } from '../features/landing/Landing';
import { Overview } from '../features/overview/Overview';
import { PlannerPage } from '../features/planner/Planner';
import { ResultsPage } from '../features/results/Results';
import { Tutorial } from '../features/tutorial/Tutorial';
import {
  advisorLocalCourses,
  advisorMessaging,
  createAdvisorGateway,
  readAdvisorCourseContext,
  type AdvisorMessaging,
} from '../lib/advisorGateway';
import { apiClient } from '../lib/apiClient';
import { useAppState } from './state/useAppState';
import { AdvisorContext } from '../features/advisor/AdvisorContext';

function AdvisorRoute() {
  const location = useLocation();
  return <AdvisorSession key={location.key} initialCourseId={readAdvisorCourseContext(location.state)?.course_id}/>;
}

function AdvisorSession({ initialCourseId }: { initialCourseId: string | undefined }) {
  const { catalog, locale, selection, academicRecord } = useAppState();
  const [courseId, setCourseId] = useState(initialCourseId ?? '');
  const [sharePlan, setSharePlan] = useState(false);
  const studentPlan = useMemo(() => {
    if (!sharePlan) return undefined;
    const { completed_passed_credit_hours, department_approvals, is_final_semester, placement_exam_scores, exempted_course_ids } = academicRecord.context;
    return {
      completed_course_ids: selection.completed,
      desired_course_ids: selection.desired,
      ...(academicRecord.status === 'user_entered' ? { academic_context: {
        completed_passed_credit_hours, department_approvals, is_final_semester, placement_exam_scores, exempted_course_ids,
      } } : {}),
    };
  }, [academicRecord, selection, sharePlan]);
  const [messaging, setMessaging] = useState<AdvisorMessaging>('loading');
  const [releaseApproved, setReleaseApproved] = useState(false);
  const [streaming, setStreaming] = useState(false);
  const [localAcademicCourses, setLocalAcademicCourses] = useState<string[]>([]);

  useEffect(() => {
    const controller = new AbortController();
    let active = true;
    void apiClient.getAdvisorReadiness(controller.signal)
      .then((readiness) => {
        if (!active) return;
        setMessaging(advisorMessaging(readiness));
        setStreaming(Boolean(readiness && typeof readiness === 'object'
          && 'streaming' in readiness && readiness.streaming === 'ndjson'));
        setLocalAcademicCourses(advisorLocalCourses(readiness));
        setReleaseApproved(Boolean(readiness && typeof readiness === 'object'
          && 'content_release' in readiness && readiness.content_release === 'approved'));
      })
      .catch(() => {
        if (active) setMessaging('unavailable');
      });
    return () => {
      active = false;
      controller.abort();
    };
  }, []);

  const gateway = useMemo(
    () => messaging === 'available' ? createAdvisorGateway(courseId ? { course_id: courseId } : undefined, releaseApproved, studentPlan, localAcademicCourses, streaming) : undefined,
    [courseId, messaging, releaseApproved, studentPlan, localAcademicCourses, streaming],
  );
  return <Advisor gateway={gateway}
    messaging={messaging} reviewPending={!releaseApproved} selectedCourseId={courseId || undefined}
    {...(gateway ? { contextControls: <AdvisorContext locale={locale} courses={catalog?.courses ?? []}
      courseId={courseId} onCourseChange={setCourseId} plan={studentPlan} onSharePlan={setSharePlan}/> } : {})}/>;
}

export function App() {
  const { pathname } = useLocation();
  useEffect(() => {
    document.scrollingElement?.scrollTo({ top: 0, left: 0, behavior: 'instant' });
  }, [pathname]);
  return <Routes><Route element={<AppShell/>}>
    <Route path="/" element={<Landing/>}/>
    <Route path="/how-it-works" element={<Tutorial/>}/>
    <Route path="/workspace" element={<Overview/>}/>
    <Route path="/workspace/tree" element={<CourseTreePage/>}/>
    <Route path="/workspace/completed" element={<CompletedCoursesPage/>}/>
    <Route path="/workspace/planner" element={<PlannerPage/>}/>
    <Route path="/workspace/results" element={<ResultsPage/>}/>
    <Route path="/workspace/advisor" element={<AdvisorRoute/>}/>
    <Route path="/workspace/course/:courseId" element={<CourseDetailsPage/>}/>
    <Route path="/about" element={<About/>}/>
    <Route path="*" element={<Navigate to="/workspace" replace/>}/>
  </Route></Routes>;
}
