import { Routes } from '@angular/router';

import { Dashboard } from './pages/dashboard/dashboard';
import { Upload } from './pages/upload/upload';
import { Documents } from './pages/documents/documents';
import { Models } from './pages/models/models';

export const routes: Routes = [
  {
    path: '',
    component: Dashboard,
    title: 'Dashboard | Papertrail'
  },
  {
    path: 'upload',
    component: Upload,
    title: 'Upload | Papertrail'
  },
  {
    path: 'documents',
    component: Documents,
    title: 'Documents | Papertrail'
  },
  {
    path: 'models',
    component: Models,
    title: 'Models | Papertrail'
  },
  {
    path: '**',
    redirectTo: ''
  }
];
