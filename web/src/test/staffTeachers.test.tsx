import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { clearTokens, setRefreshToken } from '@/api/tokenStorage'
import type { AuthUser } from '@/api/types'
import * as authApi from '@/features/auth/api/authApi'
import { ProtectedRoute } from '@/features/auth/components/ProtectedRoute'
import { RoleGuard } from '@/features/auth/components/RoleGuard'
import { AuthProvider } from '@/features/auth/context/AuthProvider'
import { DashboardLayout } from '@/features/dashboard/components/DashboardLayout'
import { getPersonnelCapabilities } from '@/features/staffTeachers/api/staffTeachersCapabilities'
import { StaffManagementPage } from '@/features/staffTeachers/pages/StaffManagementPage'
import { TeacherManagementPage } from '@/features/staffTeachers/pages/TeacherManagementPage'
import i18n from '@/i18n'
import { ThemeProvider } from '@/lib/theme'

const ADMIN_USER: AuthUser = {
  id: 'admin-uuid-1',
  login_id: 'TEST_ADMIN_01',
  email: 'admin@asynex.local',
  first_name: 'Test',
  last_name: 'Admin',
  user_type: 'staff',
  web_role: 'admin',
  memberships: [
    {
      department_id: 'dept-1',
      department_code: 'ADMIN',
      department_name: 'University Administration',
    },
  ],
  is_active: true,
  is_staff: false,
  last_login: null,
  created_at: '2026-12-01T00:00:00Z',
}

const STAFF_USER: AuthUser = {
  ...ADMIN_USER,
  id: 'staff-uuid-1',
  login_id: 'TEST_STAFF_01',
  web_role: 'staff',
  memberships: [
    {
      department_id: 'dept-2',
      department_code: 'IT',
      department_name: 'IT Department',
    },
  ],
}

function renderWithAuth(user: AuthUser, initialPath: string) {
  vi.spyOn(authApi, 'fetchCurrentUser').mockResolvedValue(user)
  setRefreshToken('ref-token', true)

  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  })

  return render(
    <QueryClientProvider client={queryClient}>
      <ThemeProvider>
        <AuthProvider>
          <MemoryRouter initialEntries={[initialPath]}>
            <Routes>
              <Route element={<ProtectedRoute />}>
                <Route element={<RoleGuard allowedRoles={['admin']} />}>
                  <Route path="/dashboard/staff" element={<StaffManagementPage />} />
                  <Route
                    path="/dashboard/teachers"
                    element={<TeacherManagementPage />}
                  />
                </Route>
              </Route>
              <Route path="/unauthorized" element={<div>Unauthorized</div>} />
            </Routes>
          </MemoryRouter>
        </AuthProvider>
      </ThemeProvider>
    </QueryClientProvider>,
  )
}

describe('Staff & Teacher Management', () => {
  beforeEach(async () => {
    vi.restoreAllMocks()
    clearTokens()
    localStorage.clear()
    sessionStorage.clear()
    await i18n.changeLanguage('en')
  })

  it('returns accurate missing capability descriptors without inventing endpoints', () => {
    const staffCaps = getPersonnelCapabilities('staff')
    const teacherCaps = getPersonnelCapabilities('teacher')

    expect(staffCaps.every((c) => c.status === 'missing')).toBe(true)
    expect(teacherCaps.every((c) => c.status === 'missing')).toBe(true)
    expect(staffCaps.find((c) => c.id === 'listing')?.expectedEndpoint).toBe(
      'GET /api/v1/accounts/users/?user_type=staff',
    )
    expect(teacherCaps.find((c) => c.id === 'listing')?.expectedEndpoint).toBe(
      'GET /api/v1/accounts/users/?user_type=teacher',
    )
  })

  it('renders StaffManagementPage with live admin context and honest capability matrix', async () => {
    renderWithAuth(ADMIN_USER, '/dashboard/staff')

    expect(await screen.findByText('Staff Management')).toBeInTheDocument()
    expect(screen.getByText('TEST_ADMIN_01')).toBeInTheDocument()
    expect(
      screen.getByText('ADMIN — University Administration'),
    ).toBeInTheDocument()
    expect(
      screen.getByText('GET /api/v1/accounts/users/?user_type=staff'),
    ).toBeInTheDocument()
    expect(screen.getAllByText('Backend API Pending').length).toBeGreaterThan(0)
  })

  it('renders TeacherManagementPage with live admin context and teacher endpoints', async () => {
    renderWithAuth(ADMIN_USER, '/dashboard/teachers')

    expect(await screen.findByText('Teacher Management')).toBeInTheDocument()
    expect(
      screen.getByText('GET /api/v1/accounts/users/?user_type=teacher'),
    ).toBeInTheDocument()
  })

  it('blocks non-admin staff role from /dashboard/staff and /dashboard/teachers', async () => {
    renderWithAuth(STAFF_USER, '/dashboard/staff')
    expect(await screen.findByText('Unauthorized')).toBeInTheDocument()
  })

  it('shows Staff and Teachers navigation links only for admin role', async () => {
    vi.spyOn(authApi, 'fetchCurrentUser').mockResolvedValue(ADMIN_USER)
    setRefreshToken('ref-token', true)

    const { unmount } = render(
      <ThemeProvider>
        <AuthProvider>
          <MemoryRouter initialEntries={['/dashboard']}>
            <DashboardLayout>
              <div>Content</div>
            </DashboardLayout>
          </MemoryRouter>
        </AuthProvider>
      </ThemeProvider>,
    )

    expect(await screen.findByRole('link', { name: 'Staff' })).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Teachers' })).toBeInTheDocument()
    unmount()

    vi.spyOn(authApi, 'fetchCurrentUser').mockResolvedValue(STAFF_USER)
    render(
      <ThemeProvider>
        <AuthProvider>
          <MemoryRouter initialEntries={['/dashboard']}>
            <DashboardLayout>
              <div>Content</div>
            </DashboardLayout>
          </MemoryRouter>
        </AuthProvider>
      </ThemeProvider>,
    )

    expect(await screen.findByText('Content')).toBeInTheDocument()
    expect(screen.queryByRole('link', { name: 'Staff' })).not.toBeInTheDocument()
    expect(
      screen.queryByRole('link', { name: 'Teachers' }),
    ).not.toBeInTheDocument()
  })
})
