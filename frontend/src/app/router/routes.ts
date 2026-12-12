export const screenRoutes = [
  { path: '/', id: 'S01', title: 'Home', owner: 'Khaled', placeholder: false },
  { path: '/how-it-works', id: 'S02', title: 'How it works', owner: 'Khaled', placeholder: false },
  { path: '/workspace', id: 'S03', title: 'Overview', owner: 'Ammar', placeholder: false },
  { path: '/workspace/tree', id: 'S04', title: 'Course tree', owner: 'Abdullah', placeholder: false },
  { path: '/workspace/completed', id: 'S05', title: 'Completed courses', owner: 'Abdullah', placeholder: false },
  { path: '/workspace/planner', id: 'S06', title: 'Planner', owner: 'Mohammad', placeholder: true },
  { path: '/workspace/results', id: 'S07', title: 'Results', owner: 'Mohammad', placeholder: true },
  { path: '/workspace/advisor', id: 'S08', title: 'Ask RegisterGuard', owner: 'Khaled', placeholder: false },
  { path: '/workspace/course/:courseId', id: 'S09', title: 'Course details', owner: 'Abdullah', placeholder: false, showInNavigation: false },
  { path: '/about', id: 'S10', title: 'About & limitations', owner: 'Ammar', placeholder: false },
] as const;
