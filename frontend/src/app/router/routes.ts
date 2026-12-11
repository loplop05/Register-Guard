export const screenRoutes = [
  { path: '/', id: 'S01', title: 'Home', owner: 'Khaled', placeholder: true },
  { path: '/how-it-works', id: 'S02', title: 'How it works', owner: 'Khaled', placeholder: true },
  { path: '/workspace', id: 'S03', title: 'Overview', owner: 'Ammar', placeholder: false },
  { path: '/workspace/tree', id: 'S04', title: 'Course tree', owner: 'Abdullah', placeholder: true },
  { path: '/workspace/completed', id: 'S05', title: 'Completed courses', owner: 'Abdullah', placeholder: true },
  { path: '/workspace/planner', id: 'S06', title: 'Planner', owner: 'Mohammad', placeholder: true },
  { path: '/workspace/results', id: 'S07', title: 'Results', owner: 'Mohammad', placeholder: true },
  { path: '/workspace/advisor', id: 'S08', title: 'Ask RegisterGuard', owner: 'Khaled', placeholder: true },
  { path: '/workspace/course/:courseId', id: 'S09', title: 'Course details', owner: 'Abdullah', placeholder: true, showInNavigation: false },
  { path: '/about', id: 'S10', title: 'About & limitations', owner: 'Ammar', placeholder: false },
] as const;
