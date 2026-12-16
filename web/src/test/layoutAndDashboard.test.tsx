import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { clearTokens, setRefreshToken } from '@/api/tokenStorage'
import type { AuthUser } from '@/api/types'
import * as announcementsApi from '@/features/announcements/api/announcementsApi'
import * as authApi from '@/features/auth/api/authApi'
import { AuthProvider } from '@/features/auth/context/AuthProvider'
import * as departmentsApi from '@/features/departments/api/departmentsApi'
import * as staffTeachersApi from '@/features/staffTeachers/api/staffTeachersApi'
import * as teacherApi from '@/features/teacher/api/teacherApi'
import { router as appRouter } from '@/app/router'
import i18n from '@/i18n'
import { ThemeProvider } from '@/lib/theme'

const ADMIN_USER: AuthUser = {
  id: 'adm-1',
  login_id: 'TEST_ADMIN_01',
  email: 'admin@asynex.uz',
  first_name: 'Admin',
  last_name: 'User',
  user_type: 'staff',
  web_role: 'admin',
  memberships: [
    {
      department_id: 'dept-adm',
      department_code: 'ADMIN',
      department_name: 'Administration',
    },
  ],
  is_active: true,
  is_staff: true,
  last_login: null,
  created_at: '2026-12-01T00:00:00Z',
}

const STAFF_USER: AuthUser = {
  ...ADMIN_USER,
  id: 'stf-1',
  login_id: 'TEST_IT_STAFF_01',
  first_name: 'Staff',
  last_name: 'Member',
  web_role: 'staff',
  memberships: [],
  is_staff: false,
}

const TEACHER_USER: AuthUser = {
  ...ADMIN_USER,
  id: 'tch-1',
  login_id: 'TEST_TEACHER_01',
  first_name: 'Teacher',
  last_name: 'One',
  user_type: 'teacher',
  web_role: 'teacher',
  memberships: [],
  is_staff: false,
}

function renderAtRoute(initialPath: string) {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
      mutations: { retry: false },
    },
  })
  const memoryRouter = createMemoryRouter(appRouter.routes, {
    initialEntries: [initialPath],
  })

  return render(
    <QueryClientProvider client={queryClient}>
      <ThemeProvider>
        <AuthProvider>
          <RouterProvider router={memoryRouter} />
        </AuthProvider>
      </ThemeProvider>
    </QueryClientProvider>,
  )
}

describe('Shared DashboardLayout, DashboardHomePage & Navigation', () => {
  beforeEach(async () => {
    vi.restoreAllMocks()
    clearTokens()
    localStorage.clear()
    sessionStorage.clear()
    await i18n.changeLanguage('en')
    setRefreshToken('refresh-token', true)
  })

  it('renders shared sidebar, header, language selector, and real counts on Admin Dashboard', async () => {
    vi.spyOn(authApi, 'fetchCurrentUser').mockResolvedValue(ADMIN_USER)
    vi.spyOn(staffTeachersApi, 'listUsers').mockImplementation(async (params) => ({
      count: params.user_type === 'staff' ? 4 : 9,
      next: null,
      previous: null,
      results: [],
    }))
    vi.spyOn(departmentsApi, 'listDepartments').mockResolvedValue({
      count: 3,
      next: null,
      previous: null,
      results: [],
    })
    vi.spyOn(announcementsApi, 'listManagedAnnouncements').mockResolvedValue({
      count: 7,
      next: null,
      previous: null,
      results: [],
    })

    renderAtRoute('/dashboard')

    expect(await screen.findByText('Welcome, Admin User')).toBeInTheDocument()
    expect(await screen.findByText('4')).toBeInTheDocument()
    expect(await screen.findByText('9')).toBeInTheDocument()
    expect(await screen.findByText('3')).toBeInTheDocument()
    expect(await screen.findByText('7')).toBeInTheDocument()

    // Header & sidebar controls
    expect(screen.getAllByText('TEST_ADMIN_01').length).toBeGreaterThanOrEqual(2)
    expect(screen.getByLabelText('Language')).toBeInTheDocument()
    expect(screen.getByLabelText('Notifications')).toBeInTheDocument()

    // Obsolete "Users" nav item must not be present
    expect(screen.queryByRole('link', { name: /^Users$/i })).not.toBeInTheDocument()
    expect(screen.getAllByRole('link', { name: /^Staff$/i }).length).toBeGreaterThanOrEqual(1)
    expect(screen.getAllByRole('link', { name: /^Teachers$/i }).length).toBeGreaterThanOrEqual(1)
  })

  it('keeps shared DashboardLayout visible on feature pages (e.g., /dashboard/students)', async () => {
    vi.spyOn(authApi, 'fetchCurrentUser').mockResolvedValue(STAFF_USER)

    renderAtRoute('/dashboard/students')

    expect(await screen.findByText('Student Management')).toBeInTheDocument()
    expect(screen.getByText('TEST_IT_STAFF_01')).toBeInTheDocument()
    expect(screen.getByLabelText('Language')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /Activation Codes/i })).toBeInTheDocument()
    expect(screen.queryByRole('link', { name: /^Departments$/i })).not.toBeInTheDocument()
  })

  it('renders Staff Dashboard with empty departments state and graceful fallback on API error', async () => {
    vi.spyOn(authApi, 'fetchCurrentUser').mockResolvedValue(STAFF_USER)
    vi.spyOn(announcementsApi, 'listManagedAnnouncements').mockRejectedValue(
      new Error('Forbidden'),
    )

    renderAtRoute('/dashboard')

    expect(await screen.findByText('Welcome, Staff Member')).toBeInTheDocument()
    expect(screen.getByText('No active department memberships')).toBeInTheDocument()
    expect((await screen.findAllByText('—')).length).toBeGreaterThan(0)
  })

  it('renders Teacher DashboardHomePage with live counts and shared Teacher sidebar', async () => {
    vi.spyOn(authApi, 'fetchCurrentUser').mockResolvedValue(TEACHER_USER)
    vi.spyOn(teacherApi, 'listTeacherCourses').mockResolvedValue([
      {
        id: 'co-1',
        code: 'CS101',
        subject: 'sub-1',
        subject_code: 'CS101',
        subject_name: 'Intro to CS',
        academic_term: 'term-1',
        academic_term_name: 'Fall 2026',
        academic_groups: [],
        is_active: true,
        created_at: '2026-12-01T00:00:00Z',
      },
    ])
    vi.spyOn(teacherApi, 'listTeacherGroups').mockResolvedValue([])
    vi.spyOn(teacherApi, 'getTeacherTimetable').mockResolvedValue({
      date: '2026-12-16',
      weekday: 3,
      weekday_name: 'Wednesday',
      count: 2,
      lessons: [],
    })

    renderAtRoute('/dashboard')

    expect(await screen.findByText('Welcome, Teacher One')).toBeInTheDocument()
    expect(await screen.findByText('1')).toBeInTheDocument()
    expect(await screen.findByText('0')).toBeInTheDocument()
    expect(await screen.findByText('2')).toBeInTheDocument()
    expect(screen.getAllByRole('link', { name: /Teacher Workspace/i }).length).toBeGreaterThanOrEqual(2)
    expect(screen.getAllByRole('link', { name: /Attendance/i }).length).toBeGreaterThanOrEqual(2)
    expect(screen.getAllByRole('link', { name: /Grades/i }).length).toBeGreaterThanOrEqual(2)
  })

  it('redirects obsolete /dashboard/users route to /dashboard/staff for Admin', async () => {
    vi.spyOn(authApi, 'fetchCurrentUser').mockResolvedValue(ADMIN_USER)
    vi.spyOn(staffTeachersApi, 'listUsers').mockResolvedValue({
      count: 0,
      next: null,
      previous: null,
      results: [],
    })
    vi.spyOn(departmentsApi, 'listDepartments').mockResolvedValue({
      count: 0,
      next: null,
      previous: null,
      results: [],
    })

    renderAtRoute('/dashboard/users')

    expect(await screen.findByText('Staff Management')).toBeInTheDocument()
    expect(screen.getByText('TEST_ADMIN_01')).toBeInTheDocument()
  })
})
