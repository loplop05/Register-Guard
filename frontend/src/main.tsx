import React from 'react';
import ReactDOM from 'react-dom/client';
import { BrowserRouter, HashRouter } from 'react-router-dom';
import { App } from './app/App';
import { AppStateProvider } from './app/state/AppState';
import './styles/tokens.css';
import './styles/global.css';

const Router = import.meta.env.MODE === 'pages' ? HashRouter : BrowserRouter;

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode><Router><AppStateProvider><App/></AppStateProvider></Router></React.StrictMode>,
);
