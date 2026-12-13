import { Navigate, Route, Routes } from 'react-router-dom';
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
import { createAdvisorGateway } from '../lib/advisorGateway';

const advisorGateway = createAdvisorGateway();

export function App() {
  return <Routes><Route element={<AppShell/>}>
    <Route path="/" element={<Landing/>}/>
    <Route path="/how-it-works" element={<Tutorial/>}/>
    <Route path="/workspace" element={<Overview/>}/>
    <Route path="/workspace/tree" element={<CourseTreePage/>}/>
    <Route path="/workspace/completed" element={<CompletedCoursesPage/>}/>
    <Route path="/workspace/planner" element={<PlannerPage/>}/>
    <Route path="/workspace/results" element={<ResultsPage/>}/>
    <Route path="/workspace/advisor" element={<Advisor gateway={advisorGateway}/>}/>
    <Route path="/workspace/course/:courseId" element={<CourseDetailsPage/>}/>
    <Route path="/about" element={<About/>}/>
    <Route path="*" element={<Navigate to="/workspace" replace/>}/>
  </Route></Routes>;
}
