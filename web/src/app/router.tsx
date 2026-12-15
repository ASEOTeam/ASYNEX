import { createBrowserRouter, Navigate } from 'react-router-dom'

import { ProtectedRoute } from '@/features/auth/components/ProtectedRoute'
import { RoleGuard } from '@/features/auth/components/RoleGuard'
import { LoginPage } from '@/features/auth/pages/LoginPage'
import { DashboardHomePage } from '@/features/dashboard/pages/DashboardHomePage'
import { ModulePlaceholderPage } from '@/features/dashboard/pages/ModulePlaceholderPage'

import { UnauthorizedPage } from './UnauthorizedPage'

export const router = createBrowserRouter([
  { path: '/', element: <Navigate to="/dashboard" replace /> },
  { path: '/login', element: <LoginPage /> },
  { path: '/unauthorized', element: <UnauthorizedPage /> },
  {
    element: <ProtectedRoute />,
    children: [
      { path: '/dashboard', element: <DashboardHomePage /> },
      {
        path: '/dashboard/settings',
        element: (
          <ModulePlaceholderPage
            titleKey="nav.settings"
            apiReady
            endpointNote="Theme & language preferences (local) + /api/v1/auth/me/"
          />
        ),
      },
      {
        element: <RoleGuard allowedRoles={['admin', 'staff']} />,
        children: [
          {
            path: '/dashboard/students',
            element: (
              <ModulePlaceholderPage
                titleKey="nav.students"
                apiReady
                endpointNote="POST /api/v1/accounts/students/provision/ (list endpoint pending)"
              />
            ),
          },
          {
            path: '/dashboard/activation-codes',
            element: (
              <ModulePlaceholderPage
                titleKey="nav.activationCodes"
                apiReady
                endpointNote="POST /api/v1/accounts/students/reissue-activation/"
              />
            ),
          },
          {
            path: '/dashboard/announcements',
            element: (
              <ModulePlaceholderPage
                titleKey="nav.announcements"
                apiReady
                endpointNote="POST /api/v1/announcements/, /{id}/publish/, /{id}/archive/"
              />
            ),
          },
        ],
      },
      {
        element: <RoleGuard allowedRoles={['admin']} />,
        children: [
          {
            path: '/dashboard/users',
            element: (
              <ModulePlaceholderPage
                titleKey="nav.users"
                apiReady={false}
                endpointNote="Pending backend: GET /api/v1/accounts/users/"
              />
            ),
          },
          {
            path: '/dashboard/departments',
            element: (
              <ModulePlaceholderPage
                titleKey="nav.departments"
                apiReady={false}
                endpointNote="Pending backend: GET /api/v1/organization/departments/"
              />
            ),
          },
          {
            path: '/dashboard/roles',
            element: (
              <ModulePlaceholderPage
                titleKey="nav.roles"
                apiReady={false}
                endpointNote="Pending backend: RBAC roles & assignments endpoints"
              />
            ),
          },
        ],
      },
      {
        element: <RoleGuard allowedRoles={['teacher']} />,
        children: [
          {
            path: '/dashboard/attendance',
            element: (
              <ModulePlaceholderPage
                titleKey="nav.attendance"
                apiReady
                endpointNote="POST /api/v1/attendance/sessions/, GET .../roster/, PUT .../records/"
              />
            ),
          },
          {
            path: '/dashboard/grades',
            element: (
              <ModulePlaceholderPage
                titleKey="nav.grades"
                apiReady
                endpointNote="POST /api/v1/grading/assessments/, GET .../courses/{id}/grades/"
              />
            ),
          },
        ],
      },
    ],
  },
  { path: '*', element: <Navigate to="/dashboard" replace /> },
])
