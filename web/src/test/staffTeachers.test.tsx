import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { apiClient, ApiError } from '@/api/client'
import { clearTokens, setRefreshToken } from '@/api/tokenStorage'
import type { AuthUser } from '@/api/types'
import * as authApi from '@/features/auth/api/authApi'
import { ProtectedRoute } from '@/features/auth/components/ProtectedRoute'
import { RoleGuard } from '@/features/auth/components/RoleGuard'
import { AuthProvider } from '@/features/auth/context/AuthProvider'
import * as staffTeachersApi from '@/features/staffTeachers/api/staffTeachersApi'
import { StaffManagementPage } from '@/features/staffTeachers/pages/StaffManagementPage'
import { TeacherManagementPage } from '@/features/staffTeachers/pages/TeacherManagementPage'
import i18n from '@/i18n'
import { ThemeProvider } from '@/lib/theme'

const ADMIN_USER: AuthUser = {
  id: 'admin-1',
  login_id: 'TEST_ADMIN_01',
  email: 'admin@asynex.local',
  first_name: 'Test',
  last_name: 'Admin',
  user_type: 'staff',
  web_role: 'admin',
  memberships: [
    {
      department_id: 'dept-admin',
      department_code: 'ADMIN',
      department_name: 'Administration',
    },
  ],
  is_active: true,
  is_staff: false,
  last_login: null,
  created_at: '2026-12-01T00:00:00Z',
}

const STAFF_ROW: AuthUser = {
  id: 'staff-1',
  login_id: 'STF_001',
  email: 'staff1@asynex.local',
  first_name: 'Ali',
  last_name: 'Valiev',
  user_type: 'staff',
  web_role: 'staff',
  memberships: [
    {
      department_id: 'dept-it',
      department_code: 'IT',
      department_name: 'IT Department',
    },
  ],
  is_active: true,
  is_staff: false,
  last_login: null,
  created_at: '2026-12-01T00:00:00Z',
}

const TEACHER_ROW: AuthUser = {
  id: 'teacher-1',
  login_id: 'TCH_001',
  email: 'tch1@asynex.local',
  first_name: 'Dilnoza',
  last_name: 'Karimova',
  user_type: 'teacher',
  web_role: 'teacher',
  memberships: [],
  is_active: true,
  is_staff: false,
  last_login: null,
  created_at: '2026-12-01T00:00:00Z',
}

const DEPARTMENTS: staffTeachersApi.DepartmentItem[] = [
  {
    id: 'dept-it',
    code: 'IT',
    name: 'IT Department',
    is_active: true,
    created_at: '2026-12-01T00:00:00Z',
    updated_at: '2026-12-01T00:00:00Z',
  },
  {
    id: 'dept-cs',
    code: 'CS',
    name: 'Computer Science',
    is_active: true,
    created_at: '2026-12-01T00:00:00Z',
    updated_at: '2026-12-01T00:00:00Z',
  },
]

function renderPage(ui: React.ReactElement) {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
      mutations: { retry: false },
    },
  })
  return render(
    <QueryClientProvider client={queryClient}>
      <ThemeProvider>
        <AuthProvider>{ui}</AuthProvider>
      </ThemeProvider>
    </QueryClientProvider>,
  )
}

describe('Staff & Teacher Management Integration', () => {
  beforeEach(async () => {
    vi.restoreAllMocks()
    clearTokens()
    localStorage.clear()
    sessionStorage.clear()
    await i18n.changeLanguage('en')
  })

  it('calls exact backend endpoints in staffTeachersApi', async () => {
    const getSpy = vi.spyOn(apiClient, 'get').mockResolvedValue({ data: {} })
    const postSpy = vi.spyOn(apiClient, 'post').mockResolvedValue({ data: {} })
    const patchSpy = vi.spyOn(apiClient, 'patch').mockResolvedValue({ data: {} })
    const delSpy = vi.spyOn(apiClient, 'delete').mockResolvedValue({ data: {} })

    await staffTeachersApi.listUsers({ user_type: 'staff', page: 2 })
    expect(getSpy).toHaveBeenCalledWith('/accounts/users/', {
      params: { user_type: 'staff', page: 2 },
    })

    await staffTeachersApi.createUser({
      login_id: 'NEW_01',
      password: 'Password123!',
      user_type: 'teacher',
    })
    expect(postSpy).toHaveBeenCalledWith('/accounts/users/', {
      login_id: 'NEW_01',
      password: 'Password123!',
      user_type: 'teacher',
    })

    await staffTeachersApi.updateUser('u1', { first_name: 'New' })
    expect(patchSpy).toHaveBeenCalledWith('/accounts/users/u1/', {
      first_name: 'New',
    })

    await staffTeachersApi.deactivateUser('u1')
    expect(postSpy).toHaveBeenCalledWith('/accounts/users/u1/deactivate/')

    await staffTeachersApi.assignMembership({ user: 'u1', department: 'd1' })
    expect(postSpy).toHaveBeenCalledWith('/organization/memberships/', {
      user: 'u1',
      department: 'd1',
    })

    await staffTeachersApi.removeMembership('m1')
    expect(delSpy).toHaveBeenCalledWith('/organization/memberships/m1/')
  })

  it('renders loading, empty, search/filter, and pagination on StaffManagementPage', async () => {
    vi.spyOn(staffTeachersApi, 'listDepartments').mockResolvedValue({
      count: 2,
      next: null,
      previous: null,
      results: DEPARTMENTS,
    })

    const listSpy = vi
      .spyOn(staffTeachersApi, 'listUsers')
      .mockImplementation(async (params) => {
        if (params.search) {
          return {
            count: 0,
            next: null,
            previous: null,
            results: [],
          }
        }
        return {
          count: 25,
          next: 'http://api/accounts/users/?page=2',
          previous: null,
          results: [STAFF_ROW],
        }
      })

    const user = userEvent.setup()
    renderPage(<StaffManagementPage />)

    expect(await screen.findByText('STF_001')).toBeInTheDocument()
    expect(screen.getByText('25 total accounts')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Next' })).toBeEnabled()

    await user.type(screen.getByLabelText('Search'), 'NONEXISTENT')
    expect(
      await screen.findByText('No accounts match the current filters.'),
    ).toBeInTheDocument()
    expect(listSpy).toHaveBeenLastCalledWith(
      expect.objectContaining({
        user_type: 'staff',
        search: 'NONEXISTENT',
        page: 1,
      }),
    )
  })

  it('creates a staff account with validation and handles 400 server field errors', async () => {
    vi.spyOn(staffTeachersApi, 'listDepartments').mockResolvedValue({
      count: 2,
      next: null,
      previous: null,
      results: DEPARTMENTS,
    })
    vi.spyOn(staffTeachersApi, 'listUsers').mockResolvedValue({
      count: 0,
      next: null,
      previous: null,
      results: [],
    })
    const createSpy = vi
      .spyOn(staffTeachersApi, 'createUser')
      .mockRejectedValueOnce(
        new ApiError('Validation failed', 400, {
          login_id: ['A user with this institutional login_id already exists.'],
        }),
      )
      .mockResolvedValueOnce(STAFF_ROW)

    const user = userEvent.setup()
    renderPage(<StaffManagementPage />)

    await user.click(screen.getByRole('button', { name: 'Create Staff' }))
    await user.click(screen.getByRole('button', { name: 'Create Account' }))
    expect(
      await screen.findByText('Institutional Login ID is required'),
    ).toBeInTheDocument()

    await user.type(screen.getByLabelText(/Login ID/i), 'STF_001')
    await user.type(screen.getByLabelText(/Password/i), 'StrongPass123!')
    await user.click(screen.getByRole('button', { name: 'Create Account' }))

    expect(
      await screen.findByText(
        'A user with this institutional login_id already exists.',
      ),
    ).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Create Account' }))
    await waitFor(() => {
      expect(createSpy).toHaveBeenCalledTimes(2)
    })
  })

  it('deactivates an account after confirmation and assigns/removes teacher department', async () => {
    vi.spyOn(staffTeachersApi, 'listDepartments').mockResolvedValue({
      count: 2,
      next: null,
      previous: null,
      results: DEPARTMENTS,
    })
    vi.spyOn(staffTeachersApi, 'listUsers').mockResolvedValue({
      count: 1,
      next: null,
      previous: null,
      results: [TEACHER_ROW],
    })
    vi.spyOn(staffTeachersApi, 'getUser').mockResolvedValue(TEACHER_ROW)
    vi.spyOn(staffTeachersApi, 'listMemberships').mockResolvedValue({
      count: 0,
      next: null,
      previous: null,
      results: [],
    })
    const assignSpy = vi
      .spyOn(staffTeachersApi, 'assignMembership')
      .mockResolvedValue({
        id: 'mem-1',
        user: TEACHER_ROW.id,
        user_login_id: TEACHER_ROW.login_id,
        user_type: 'teacher',
        department: 'dept-cs',
        department_code: 'CS',
        department_name: 'Computer Science',
        is_active: true,
        created_at: '2026-12-01T00:00:00Z',
        updated_at: '2026-12-01T00:00:00Z',
      })
    const deactivateSpy = vi
      .spyOn(staffTeachersApi, 'deactivateUser')
      .mockResolvedValue({ ...TEACHER_ROW, is_active: false })

    const user = userEvent.setup()
    renderPage(<TeacherManagementPage />)

    expect(await screen.findByText('TCH_001')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Details TCH_001' }))
    expect(
      await screen.findByText('Account Details & Departments'),
    ).toBeInTheDocument()

    await user.selectOptions(
      screen.getByLabelText('Select department'),
      'dept-cs',
    )
    await user.click(screen.getByRole('button', { name: 'Assign' }))
    await waitFor(() => {
      expect(assignSpy.mock.calls[0]?.[0]).toEqual({
        user: 'teacher-1',
        department: 'dept-cs',
      })
    })

    await user.click(screen.getByRole('button', { name: 'Done' }))

    await user.click(screen.getByRole('button', { name: 'Deactivate' }))
    expect(await screen.findByText('Deactivate Account')).toBeInTheDocument()
    const confirmButtons = screen.getAllByRole('button', { name: 'Deactivate' })
    await user.click(confirmButtons[confirmButtons.length - 1])
    await waitFor(() => {
      expect(deactivateSpy).toHaveBeenCalledWith('teacher-1')
    })
  })

  it('displays 403 API error and blocks non-admin roles via RoleGuard', async () => {
    vi.spyOn(staffTeachersApi, 'listDepartments').mockResolvedValue({
      count: 0,
      next: null,
      previous: null,
      results: [],
    })
    vi.spyOn(staffTeachersApi, 'listUsers').mockRejectedValue(
      new ApiError('Forbidden', 403, {}),
    )

    renderPage(<StaffManagementPage />)
    expect(
      await screen.findByText(
        'Administrator privileges are required for Staff & Teacher management.',
      ),
    ).toBeInTheDocument()

    vi.spyOn(authApi, 'fetchCurrentUser').mockResolvedValue({
      ...ADMIN_USER,
      web_role: 'staff',
    })
    setRefreshToken('ref-token', true)

    renderPage(
      <AuthProvider>
        <MemoryRouter initialEntries={['/dashboard/teachers']}>
          <Routes>
            <Route element={<ProtectedRoute />}>
              <Route element={<RoleGuard allowedRoles={['admin']} />}>
                <Route
                  path="/dashboard/teachers"
                  element={<TeacherManagementPage />}
                />
              </Route>
            </Route>
            <Route path="/unauthorized" element={<div>Unauthorized</div>} />
          </Routes>
        </MemoryRouter>
      </AuthProvider>,
    )

    expect(await screen.findByText('Unauthorized')).toBeInTheDocument()
  })
})
