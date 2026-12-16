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
  createAdvisorGateway,
  advisorMessaging,
  readAdvisorCourseContext,
  type AdvisorMessaging,
} from '../lib/advisorGateway';
import { apiClient } from '../lib/apiClient';

function AdvisorRoute() {
  const { state } = useLocation();
  const courseContext = useMemo(() => readAdvisorCourseContext(state), [state]);
  const [messaging, setMessaging] = useState<AdvisorMessaging>('loading');
  const [releaseApproved, setReleaseApproved] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    let active = true;
    void apiClient.getAdvisorReadiness(controller.signal)
      .then((readiness) => {
        if (!active) return;
        setMessaging(advisorMessaging(readiness));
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
    () => messaging === 'available' ? createAdvisorGateway(courseContext, releaseApproved) : undefined,
    [courseContext, messaging, releaseApproved],
  );
  return <Advisor key={courseContext?.course_id ?? ''} gateway={gateway} selectedCourseId={courseContext?.course_id}
    messaging={messaging} reviewPending={!releaseApproved}/>;
}

export function App() {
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
