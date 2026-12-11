import { Navigate, Route, Routes } from 'react-router-dom';
import { AppShell } from './components/layout/AppShell';
import { About } from './features/about/About';
import { Overview } from './features/overview/Overview';
import { ScreenPlaceholder } from './features/placeholders/ScreenPlaceholder';

export function App() {
  return <Routes><Route element={<AppShell/>}>
    <Route path="/" element={<ScreenPlaceholder path="/"/>}/>
    <Route path="/how-it-works" element={<ScreenPlaceholder path="/how-it-works"/>}/>
    <Route path="/workspace" element={<Overview/>}/>
    <Route path="/workspace/tree" element={<ScreenPlaceholder path="/workspace/tree"/>}/>
    <Route path="/workspace/completed" element={<ScreenPlaceholder path="/workspace/completed"/>}/>
    <Route path="/workspace/planner" element={<ScreenPlaceholder path="/workspace/planner"/>}/>
    <Route path="/workspace/results" element={<ScreenPlaceholder path="/workspace/results"/>}/>
    <Route path="/workspace/advisor" element={<ScreenPlaceholder path="/workspace/advisor"/>}/>
    <Route path="/workspace/course/:courseId" element={<ScreenPlaceholder path="/workspace/course/:courseId"/>}/>
    <Route path="/about" element={<About/>}/>
    <Route path="*" element={<Navigate to="/workspace" replace/>}/>
  </Route></Routes>;
}
