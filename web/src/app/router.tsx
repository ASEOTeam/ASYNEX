import { lazy } from 'react'
import { createBrowserRouter, Navigate } from 'react-router-dom'

import { ProtectedRoute } from '@/features/auth/components/ProtectedRoute'
import { RoleGuard } from '@/features/auth/components/RoleGuard'
import { LoginPage } from '@/features/auth/pages/LoginPage'
import { DashboardLayout } from '@/features/dashboard/components/DashboardLayout'
import { DashboardHomePage } from '@/features/dashboard/pages/DashboardHomePage'
import { ModulePlaceholderPage } from '@/features/dashboard/pages/ModulePlaceholderPage'

import { RouteSuspense } from './RouteSuspense'
import { UnauthorizedPage } from './UnauthorizedPage'

const StudentManagementPage = lazy(() =>
  import('@/features/students/pages/StudentManagementPage').then((m) => ({
    default: m.StudentManagementPage,
  })),
)
const ActivationCodesPage = lazy(() =>
  import('@/features/students/pages/ActivationCodesPage').then((m) => ({
    default: m.ActivationCodesPage,
  })),
)
const StaffManagementPage = lazy(() =>
  import('@/features/staffTeachers/pages/StaffManagementPage').then((m) => ({
    default: m.StaffManagementPage,
  })),
)
const TeacherManagementPage = lazy(() =>
  import('@/features/staffTeachers/pages/TeacherManagementPage').then((m) => ({
    default: m.TeacherManagementPage,
  })),
)
const DepartmentsPage = lazy(() =>
  import('@/features/departments/pages/DepartmentsPage').then((m) => ({
    default: m.DepartmentsPage,
  })),
)
const RbacPage = lazy(() =>
  import('@/features/rbac/pages/RbacPage').then((m) => ({
    default: m.RbacPage,
  })),
)
const AcademicManagementPage = lazy(() =>
  import('@/features/academics/pages/AcademicManagementPage').then((m) => ({
    default: m.AcademicManagementPage,
  })),
)
const TimetableManagementPage = lazy(() =>
  import('@/features/timetable/pages/TimetableManagementPage').then((m) => ({
    default: m.TimetableManagementPage,
  })),
)
const AnnouncementsPage = lazy(() =>
  import('@/features/announcements/pages/AnnouncementsPage').then((m) => ({
    default: m.AnnouncementsPage,
  })),
)
const NotificationsPage = lazy(() =>
  import('@/features/notifications/pages/NotificationsPage').then((m) => ({
    default: m.NotificationsPage,
  })),
)
const TeacherDashboardPage = lazy(() =>
  import('@/features/teacher/pages/TeacherDashboardPage').then((m) => ({
    default: m.TeacherDashboardPage,
  })),
)
const TeacherAttendancePage = lazy(() =>
  import('@/features/attendance/pages/TeacherAttendancePage').then((m) => ({
    default: m.TeacherAttendancePage,
  })),
)
const TeacherGradesPage = lazy(() =>
  import('@/features/grading/pages/TeacherGradesPage').then((m) => ({
    default: m.TeacherGradesPage,
  })),
)

export const router = createBrowserRouter([
  { path: '/', element: <Navigate to="/dashboard" replace /> },
  { path: '/login', element: <LoginPage /> },
  { path: '/unauthorized', element: <UnauthorizedPage /> },
  {
    element: <ProtectedRoute />,
    children: [
      {
        element: <DashboardLayout />,
        children: [
          { path: '/dashboard', element: <DashboardHomePage /> },
          {
            path: '/dashboard/notifications',
            element: (
              <RouteSuspense>
                <NotificationsPage />
              </RouteSuspense>
            ),
          },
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
                  <RouteSuspense>
                    <StudentManagementPage />
                  </RouteSuspense>
                ),
              },
              {
                path: '/dashboard/activation-codes',
                element: (
                  <RouteSuspense>
                    <ActivationCodesPage />
                  </RouteSuspense>
                ),
              },
              {
                path: '/dashboard/announcements',
                element: (
                  <RouteSuspense>
                    <AnnouncementsPage />
                  </RouteSuspense>
                ),
              },
            ],
          },
          {
            element: <RoleGuard allowedRoles={['admin']} />,
            children: [
              {
                path: '/dashboard/users',
                element: <Navigate to="/dashboard/staff" replace />,
              },
              {
                path: '/dashboard/staff',
                element: (
                  <RouteSuspense>
                    <StaffManagementPage />
                  </RouteSuspense>
                ),
              },
              {
                path: '/dashboard/teachers',
                element: (
                  <RouteSuspense>
                    <TeacherManagementPage />
                  </RouteSuspense>
                ),
              },
              {
                path: '/dashboard/departments',
                element: (
                  <RouteSuspense>
                    <DepartmentsPage />
                  </RouteSuspense>
                ),
              },
              {
                path: '/dashboard/roles',
                element: (
                  <RouteSuspense>
                    <RbacPage />
                  </RouteSuspense>
                ),
              },
              {
                path: '/dashboard/academics',
                element: (
                  <RouteSuspense>
                    <AcademicManagementPage />
                  </RouteSuspense>
                ),
              },
              {
                path: '/dashboard/timetable',
                element: (
                  <RouteSuspense>
                    <TimetableManagementPage />
                  </RouteSuspense>
                ),
              },
            ],
          },
          {
            element: <RoleGuard allowedRoles={['teacher']} />,
            children: [
              {
                path: '/dashboard/teacher',
                element: (
                  <RouteSuspense>
                    <TeacherDashboardPage />
                  </RouteSuspense>
                ),
              },
              {
                path: '/dashboard/attendance',
                element: (
                  <RouteSuspense>
                    <TeacherAttendancePage />
                  </RouteSuspense>
                ),
              },
              {
                path: '/dashboard/grades',
                element: (
                  <RouteSuspense>
                    <TeacherGradesPage />
                  </RouteSuspense>
                ),
              },
            ],
          },
        ],
      },
    ],
  },
  { path: '*', element: <Navigate to="/dashboard" replace /> },
])
