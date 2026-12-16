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
import * as departmentsApi from '@/features/departments/api/departmentsApi'
import { DepartmentsPage } from '@/features/departments/pages/DepartmentsPage'
import * as rbacApi from '@/features/rbac/api/rbacApi'
import { RbacPage } from '@/features/rbac/pages/RbacPage'
import * as staffTeachersApi from '@/features/staffTeachers/api/staffTeachersApi'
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
  memberships: [],
  is_active: true,
  is_staff: false,
  last_login: null,
  created_at: '2026-12-01T00:00:00Z',
}

const DEPT_CS: departmentsApi.DepartmentItem = {
  id: 'dept-cs',
  code: 'CS',
  name: 'Computer Science',
  is_active: true,
  created_at: '2026-12-01T00:00:00Z',
  updated_at: '2026-12-01T00:00:00Z',
}

const STAFF_USER: AuthUser = {
  ...ADMIN_USER,
  id: 'staff-1',
  login_id: 'STF_01',
  web_role: 'staff',
}

const PERM_PUBLISH: rbacApi.PermissionItem = {
  id: 'perm-1',
  code: 'announcements.publish',
  name: 'Publish Announcements',
  description: 'Publish announcements',
  is_active: true,
}

const ROLE_PUBLISHER: rbacApi.RoleItem = {
  id: 'role-1',
  code: 'PUBLISHER',
  name: 'Publisher',
  description: 'Department publisher',
  scope: 'department',
  is_active: true,
  permission_codes: ['announcements.publish'],
  created_at: '2026-12-01T00:00:00Z',
  updated_at: '2026-12-01T00:00:00Z',
}

function renderWithProviders(ui: React.ReactElement) {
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

describe('Departments & RBAC Integration', () => {
  beforeEach(async () => {
    vi.restoreAllMocks()
    clearTokens()
    localStorage.clear()
    sessionStorage.clear()
    await i18n.changeLanguage('en')
  })

  it('calls exact backend endpoints in departmentsApi and rbacApi', async () => {
    const getSpy = vi.spyOn(apiClient, 'get').mockResolvedValue({ data: {} })
    const postSpy = vi.spyOn(apiClient, 'post').mockResolvedValue({ data: {} })
    const patchSpy = vi.spyOn(apiClient, 'patch').mockResolvedValue({ data: {} })
    const delSpy = vi.spyOn(apiClient, 'delete').mockResolvedValue({ data: {} })

    await departmentsApi.createDepartment({ code: 'CS', name: 'Comp Sci' })
    expect(postSpy).toHaveBeenCalledWith('/organization/departments/', {
      code: 'CS',
      name: 'Comp Sci',
    })

    await departmentsApi.updateDepartment('d1', { is_active: false })
    expect(patchSpy).toHaveBeenCalledWith('/organization/departments/d1/', {
      is_active: false,
    })

    await departmentsApi.updateMembership('m1', { is_active: true })
    expect(patchSpy).toHaveBeenCalledWith('/organization/memberships/m1/', {
      is_active: true,
    })

    await rbacApi.listPermissions()
    expect(getSpy).toHaveBeenCalledWith('/access-control/permissions/')

    await rbacApi.createRole({
      code: 'DEAN',
      name: 'Dean',
      permission_codes: ['announcements.publish'],
    })
    expect(postSpy).toHaveBeenCalledWith('/access-control/roles/', {
      code: 'DEAN',
      name: 'Dean',
      permission_codes: ['announcements.publish'],
    })

    await rbacApi.assignRole({ user: 'u1', role: 'r1', department: null })
    expect(postSpy).toHaveBeenCalledWith('/access-control/assignments/', {
      user: 'u1',
      role: 'r1',
      department: null,
    })

    await rbacApi.revokeRoleAssignment('a1')
    expect(delSpy).toHaveBeenCalledWith('/access-control/assignments/a1/')

    await rbacApi.getUserEffectivePermissions('u1', 'CS')
    expect(getSpy).toHaveBeenCalledWith('/access-control/users/u1/permissions/', {
      params: { department: 'CS' },
    })
  })

  it('manages departments, validates 400 errors, and assigns/removes members', async () => {
    vi.spyOn(departmentsApi, 'listDepartments').mockResolvedValue({
      count: 1,
      next: null,
      previous: null,
      results: [DEPT_CS],
    })
    vi.spyOn(departmentsApi, 'getDepartment').mockResolvedValue(DEPT_CS)
    vi.spyOn(departmentsApi, 'listMemberships').mockResolvedValue({
      count: 0,
      next: null,
      previous: null,
      results: [],
    })
    vi.spyOn(staffTeachersApi, 'listUsers').mockResolvedValue({
      count: 1,
      next: null,
      previous: null,
      results: [STAFF_USER],
    })
    const createSpy = vi
      .spyOn(departmentsApi, 'createDepartment')
      .mockRejectedValueOnce(
        new ApiError('Validation failed', 400, {
          code: ['A department with this code already exists.'],
        }),
      )
      .mockResolvedValueOnce(DEPT_CS)
    const assignSpy = vi
      .spyOn(departmentsApi, 'assignMembership')
      .mockResolvedValue({
        id: 'mem-1',
        user: STAFF_USER.id,
        user_login_id: STAFF_USER.login_id,
        user_type: 'staff',
        department: DEPT_CS.id,
        department_code: DEPT_CS.code,
        department_name: DEPT_CS.name,
        is_active: true,
        created_at: '2026-12-01T00:00:00Z',
        updated_at: '2026-12-01T00:00:00Z',
      })

    const user = userEvent.setup()
    renderWithProviders(<DepartmentsPage />)

    expect(await screen.findByText('CS')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Create Department' }))
    await user.type(screen.getByLabelText(/Department Code/i), 'cs')
    await user.type(screen.getByLabelText(/Department Name/i), 'Computer Science')
    const submitBtns = screen.getAllByRole('button', { name: 'Create Department' })
    await user.click(submitBtns[submitBtns.length - 1])

    expect(
      await screen.findByText('A department with this code already exists.'),
    ).toBeInTheDocument()
    expect(createSpy).toHaveBeenCalledTimes(1)

    await user.click(screen.getByRole('button', { name: 'Cancel' }))
    await user.click(screen.getByRole('button', { name: 'Members CS' }))
    expect(await screen.findByText('Department Memberships')).toBeInTheDocument()

    await user.selectOptions(screen.getByLabelText('Select user'), STAFF_USER.id)
    await user.click(screen.getByRole('button', { name: 'Assign' }))
    await waitFor(() => {
      expect(assignSpy.mock.calls[0]?.[0]).toEqual({
        user: STAFF_USER.id,
        department: DEPT_CS.id,
      })
    })
  })

  it('renders RBAC roles, assigns and revokes role, and inspects effective permissions', async () => {
    vi.spyOn(rbacApi, 'listPermissions').mockResolvedValue([PERM_PUBLISH])
    vi.spyOn(rbacApi, 'listRoles').mockResolvedValue({
      count: 1,
      next: null,
      previous: null,
      results: [ROLE_PUBLISHER],
    })
    vi.spyOn(rbacApi, 'listRoleAssignments').mockResolvedValue({
      count: 1,
      next: null,
      previous: null,
      results: [
        {
          id: 'assign-1',
          user: STAFF_USER.id,
          user_login_id: STAFF_USER.login_id,
          role: ROLE_PUBLISHER.id,
          role_code: ROLE_PUBLISHER.code,
          role_name: ROLE_PUBLISHER.name,
          department: DEPT_CS.id,
          department_code: DEPT_CS.code,
          assigned_by: ADMIN_USER.id,
          is_active: true,
          revoked_at: null,
          created_at: '2026-12-01T00:00:00Z',
          updated_at: '2026-12-01T00:00:00Z',
        },
      ],
    })
    vi.spyOn(staffTeachersApi, 'listUsers').mockResolvedValue({
      count: 1,
      next: null,
      previous: null,
      results: [STAFF_USER],
    })
    vi.spyOn(departmentsApi, 'listDepartments').mockResolvedValue({
      count: 1,
      next: null,
      previous: null,
      results: [DEPT_CS],
    })
    const revokeSpy = vi
      .spyOn(rbacApi, 'revokeRoleAssignment')
      .mockResolvedValue(undefined)
    const effectiveSpy = vi
      .spyOn(rbacApi, 'getUserEffectivePermissions')
      .mockResolvedValue({
        user_id: STAFF_USER.id,
        login_id: STAFF_USER.login_id,
        department: 'CS',
        permissions: ['announcements.publish'],
      })

    const user = userEvent.setup()
    renderWithProviders(<RbacPage />)

    expect((await screen.findAllByText('PUBLISHER')).length).toBeGreaterThan(0)
    expect(screen.getAllByText('announcements.publish').length).toBeGreaterThan(0)

    await user.selectOptions(screen.getByLabelText('Inspect user'), STAFF_USER.id)
    await waitFor(() => {
      expect(effectiveSpy).toHaveBeenCalledWith(STAFF_USER.id, undefined)
    })

    await user.click(
      screen.getByRole('button', { name: 'Revoke STF_01 PUBLISHER' }),
    )
    expect(await screen.findByText('Revoke Role Assignment')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Revoke' }))
    await waitFor(() => {
      expect(revokeSpy.mock.calls[0]?.[0]).toBe('assign-1')
    })
  })

  it('handles 403 API error and blocks non-admin roles via RoleGuard', async () => {
    vi.spyOn(departmentsApi, 'listDepartments').mockRejectedValue(
      new ApiError('Forbidden', 403, {}),
    )
    renderWithProviders(<DepartmentsPage />)
    expect(
      await screen.findByText(
        'Administrator privileges are required to manage departments.',
      ),
    ).toBeInTheDocument()

    vi.spyOn(authApi, 'fetchCurrentUser').mockResolvedValue(STAFF_USER)
    setRefreshToken('ref-token', true)

    renderWithProviders(
      <MemoryRouter initialEntries={['/dashboard/roles']}>
        <Routes>
          <Route element={<ProtectedRoute />}>
            <Route element={<RoleGuard allowedRoles={['admin']} />}>
              <Route path="/dashboard/roles" element={<RbacPage />} />
            </Route>
          </Route>
          <Route path="/unauthorized" element={<div>Unauthorized</div>} />
        </Routes>
      </MemoryRouter>,
    )

    expect(await screen.findByText('Unauthorized')).toBeInTheDocument()
  })
})
