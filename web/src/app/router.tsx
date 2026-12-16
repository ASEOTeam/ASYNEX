import { createBrowserRouter, Navigate } from 'react-router-dom'

import { ProtectedRoute } from '@/features/auth/components/ProtectedRoute'
import { RoleGuard } from '@/features/auth/components/RoleGuard'
import { LoginPage } from '@/features/auth/pages/LoginPage'
import { DashboardHomePage } from '@/features/dashboard/pages/DashboardHomePage'
import { ModulePlaceholderPage } from '@/features/dashboard/pages/ModulePlaceholderPage'
import { ActivationCodesPage } from '@/features/students/pages/ActivationCodesPage'
import { StudentManagementPage } from '@/features/students/pages/StudentManagementPage'
import { StaffManagementPage } from '@/features/staffTeachers/pages/StaffManagementPage'
import { TeacherManagementPage } from '@/features/staffTeachers/pages/TeacherManagementPage'
import { DepartmentsPage } from '@/features/departments/pages/DepartmentsPage'
import { RbacPage } from '@/features/rbac/pages/RbacPage'
import { AcademicManagementPage } from '@/features/academics/pages/AcademicManagementPage'
import { TimetableManagementPage } from '@/features/timetable/pages/TimetableManagementPage'
import { AnnouncementsPage } from '@/features/announcements/pages/AnnouncementsPage'
import { NotificationsPage } from '@/features/notifications/pages/NotificationsPage'

import { UnauthorizedPage } from './UnauthorizedPage'

export const router = createBrowserRouter([
  { path: '/', element: <Navigate to="/dashboard" replace /> },
  { path: '/login', element: <LoginPage /> },
  { path: '/unauthorized', element: <UnauthorizedPage /> },
  {
    element: <ProtectedRoute />,
    children: [
      { path: '/dashboard', element: <DashboardHomePage /> },
      { path: '/dashboard/notifications', element: <NotificationsPage /> },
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
            element: <StudentManagementPage />,
          },
          {
            path: '/dashboard/activation-codes',
            element: <ActivationCodesPage />,
          },
          {
            path: '/dashboard/announcements',
            element: <AnnouncementsPage />,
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
            path: '/dashboard/staff',
            element: <StaffManagementPage />,
          },
          {
            path: '/dashboard/teachers',
            element: <TeacherManagementPage />,
          },
          {
            path: '/dashboard/departments',
            element: <DepartmentsPage />,
          },
          {
            path: '/dashboard/roles',
            element: <RbacPage />,
          },
          {
            path: '/dashboard/academics',
            element: <AcademicManagementPage />,
          },
          {
            path: '/dashboard/timetable',
            element: <TimetableManagementPage />,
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
