import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ApiError } from '@/api/client'
import * as authApi from '@/features/auth/api/authApi'
import { RoleGuard } from '@/features/auth/components/RoleGuard'
import { AuthProvider } from '@/features/auth/context/AuthProvider'
import * as studentsApi from '@/features/students/api/studentsApi'
import { ActivationCodesPage } from '@/features/students/pages/ActivationCodesPage'
import { StudentManagementPage } from '@/features/students/pages/StudentManagementPage'
import i18n from '@/i18n'
import { ThemeProvider } from '@/lib/theme'

function renderWithProviders(ui: React.ReactElement) {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
      mutations: { retry: false },
    },
  })

  return render(
    <QueryClientProvider client={queryClient}>
      <ThemeProvider>{ui}</ThemeProvider>
    </QueryClientProvider>,
  )
}

describe('StudentManagementPage & ActivationCodesPage', () => {
  beforeEach(async () => {
    vi.restoreAllMocks()
    localStorage.clear()
    sessionStorage.clear()
    await i18n.changeLanguage('en')
  })

  it('validates provisioning form and blocks empty login_id or invalid email', async () => {
    const spy = vi.spyOn(studentsApi, 'provisionStudent')
    const user = userEvent.setup()

    renderWithProviders(<StudentManagementPage />)

    await user.click(screen.getByRole('button', { name: 'Provision Student' }))
    expect(
      await screen.findByText('Institutional Login ID is required'),
    ).toBeInTheDocument()

    await user.type(
      screen.getByLabelText(/Institutional Login ID/i, { selector: '#provision-login-id' }),
      'STUDENT_01',
    )
    await user.type(
      screen.getByLabelText(/Email/i),
      'not-an-email',
    )
    await user.click(screen.getByRole('button', { name: 'Provision Student' }))

    expect(
      await screen.findByText('Enter a valid email address'),
    ).toBeInTheDocument()
    expect(spy).not.toHaveBeenCalled()
  })

  it('provisions a student after confirmation, shows code once, copies it, and never persists it', async () => {
    const spy = vi.spyOn(studentsApi, 'provisionStudent').mockResolvedValue({
      user_id: 'stu-uuid-1',
      login_id: 'STUDENT_2026_001',
      first_name: 'Aziz',
      last_name: 'Karimov',
      email: 'aziz@university.uz',
      user_type: 'student',
      is_active: false,
      activation_code: 'ACT-ONE-TIME-999',
      expires_at: '2026-12-18T12:00:00Z',
    })

    const user = userEvent.setup()
    const writeTextMock = vi
      .spyOn(navigator.clipboard, 'writeText')
      .mockResolvedValue(undefined)
    renderWithProviders(<StudentManagementPage />)

    await user.type(
      screen.getByLabelText(/Institutional Login ID/i, { selector: '#provision-login-id' }),
      'STUDENT_2026_001',
    )
    await user.type(screen.getByLabelText(/First Name/i), 'Aziz')
    await user.type(screen.getByLabelText(/Last Name/i), 'Karimov')
    await user.type(screen.getByLabelText(/Email/i), 'aziz@university.uz')

    await user.click(screen.getByRole('button', { name: 'Provision Student' }))

    expect(
      await screen.findByText('Confirm Student Provisioning'),
    ).toBeInTheDocument()
    expect(spy).not.toHaveBeenCalled()

    await user.click(screen.getByRole('button', { name: 'Confirm & Create' }))

    await waitFor(() => {
      expect(spy).toHaveBeenCalledTimes(1)
      expect(spy.mock.calls[0]?.[0]).toEqual({
        login_id: 'STUDENT_2026_001',
        first_name: 'Aziz',
        last_name: 'Karimov',
        email: 'aziz@university.uz',
      })
    })

    const codeElement = await screen.findByTestId('one-time-activation-code')
    expect(codeElement).toHaveTextContent('ACT-ONE-TIME-999')

    await user.click(screen.getByRole('button', { name: 'Copy' }))
    expect(writeTextMock).toHaveBeenCalledWith('ACT-ONE-TIME-999')
    expect(await screen.findByText('Copied')).toBeInTheDocument()

    expect(JSON.stringify(localStorage)).not.toContain('ACT-ONE-TIME-999')
    expect(JSON.stringify(sessionStorage)).not.toContain('ACT-ONE-TIME-999')

    await user.click(screen.getByRole('button', { name: 'Done' }))
    await waitFor(() => {
      expect(
        screen.queryByTestId('one-time-activation-code'),
      ).not.toBeInTheDocument()
    })
  })

  it('displays Django 400 field errors and 403 IT_Staff errors on provision', async () => {
    const spy = vi
      .spyOn(studentsApi, 'provisionStudent')
      .mockRejectedValueOnce(
        new ApiError('Validation failed', 400, {
          login_id: ['A user with this institutional login_id already exists.'],
        }),
      )
      .mockRejectedValueOnce(
        new ApiError('You do not have permission to perform this action.', 403, {}),
      )

    const user = userEvent.setup()
    renderWithProviders(<StudentManagementPage />)

    await user.type(
      screen.getByLabelText(/Institutional Login ID/i, { selector: '#provision-login-id' }),
      'DUP_STUDENT',
    )
    await user.click(screen.getByRole('button', { name: 'Provision Student' }))
    await user.click(screen.getByRole('button', { name: 'Confirm & Create' }))

    expect(
      await screen.findByText(
        'A user with this institutional login_id already exists.',
      ),
    ).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Provision Student' }))
    await user.click(screen.getByRole('button', { name: 'Confirm & Create' }))

    expect(
      await screen.findByText(
        /Permission denied\. Your account does not have IT_Staff permission/i,
      ),
    ).toBeInTheDocument()
    expect(spy).toHaveBeenCalledTimes(2)
  })

  it('reissues activation code after confirmation and handles 404/400/403 errors', async () => {
    const spy = vi
      .spyOn(studentsApi, 'reissueStudentActivation')
      .mockResolvedValueOnce({
        user_id: 'stu-uuid-2',
        login_id: 'TEST_STUDENT_01',
        first_name: 'Test',
        last_name: 'Student',
        email: null,
        user_type: 'student',
        is_active: false,
        activation_code: 'REISSUE-CODE-777',
        expires_at: '2026-12-18T12:00:00Z',
      })
      .mockRejectedValueOnce(
        new ApiError('Student account not found.', 404, {
          detail: ['Student account not found.'],
        }),
      )
      .mockRejectedValueOnce(
        new ApiError('This student account is already activated.', 400, {
          detail: ['This student account is already activated.'],
        }),
      )

    const user = userEvent.setup()
    renderWithProviders(<ActivationCodesPage />)

    await user.type(
      screen.getByLabelText(/Institutional Login ID/i),
      'TEST_STUDENT_01',
    )
    await user.click(screen.getByRole('button', { name: 'Reissue Code' }))
    expect(await screen.findByText('Confirm Code Reissue')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Confirm & Reissue' }))

    expect(await screen.findByTestId('one-time-activation-code')).toHaveTextContent(
      'REISSUE-CODE-777',
    )
    expect(JSON.stringify(localStorage)).not.toContain('REISSUE-CODE-777')
    await user.click(screen.getByRole('button', { name: 'Done' }))

    await user.type(
      screen.getByLabelText(/Institutional Login ID/i),
      'MISSING_01',
    )
    await user.click(screen.getByRole('button', { name: 'Reissue Code' }))
    await user.click(screen.getByRole('button', { name: 'Confirm & Reissue' }))
    expect(
      await screen.findByText('Student account not found.'),
    ).toBeInTheDocument()

    await user.clear(screen.getByLabelText(/Institutional Login ID/i))
    await user.type(
      screen.getByLabelText(/Institutional Login ID/i),
      'ACTIVE_01',
    )
    await user.click(screen.getByRole('button', { name: 'Reissue Code' }))
    await user.click(screen.getByRole('button', { name: 'Confirm & Reissue' }))
    expect(
      await screen.findByText('This student account is already activated.'),
    ).toBeInTheDocument()

    expect(spy).toHaveBeenCalledTimes(3)
  })

  it('displays honest missing-endpoint notice for student directory instead of fake data', () => {
    renderWithProviders(<StudentManagementPage />)
    expect(screen.getByText('Student Directory')).toBeInTheDocument()
    expect(
      screen.getByText(/GET \/api\/v1\/accounts\/students\//i),
    ).toBeInTheDocument()
  })

  it('blocks teacher role from accessing /dashboard/students via RoleGuard', async () => {
    vi.spyOn(authApi, 'fetchCurrentUser').mockResolvedValue({
      id: 't1',
      login_id: 'TEST_TEACHER_01',
      email: null,
      first_name: 'Test',
      last_name: 'Teacher',
      user_type: 'teacher',
      web_role: 'teacher',
      memberships: [],
      is_active: true,
      is_staff: false,
      last_login: null,
      created_at: '2026-12-01T00:00:00Z',
    })
    localStorage.setItem('asynex_access_token', 'acc-teacher')
    localStorage.setItem('asynex_refresh_token', 'ref-teacher')

    renderWithProviders(
      <AuthProvider>
        <MemoryRouter initialEntries={['/dashboard/students']}>
          <Routes>
            <Route element={<RoleGuard allowedRoles={['admin', 'staff']} />}>
              <Route
                path="/dashboard/students"
                element={<StudentManagementPage />}
              />
            </Route>
            <Route path="/unauthorized" element={<div>Unauthorized</div>} />
          </Routes>
        </MemoryRouter>
      </AuthProvider>,
    )

    expect(await screen.findByText('Unauthorized')).toBeInTheDocument()
  })
})
