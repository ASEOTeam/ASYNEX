import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { clearTokens } from '@/api/tokenStorage'
import * as authApi from '@/features/auth/api/authApi'
import { RoleGuard } from '@/features/auth/components/RoleGuard'
import { AuthProvider } from '@/features/auth/context/AuthProvider'
import { LoginPage } from '@/features/auth/pages/LoginPage'
import '@/i18n'
import { resolveApiBaseUrl } from '@/lib/env'
import { ThemeProvider } from '@/lib/theme'

describe('resolveApiBaseUrl', () => {
  it('strips trailing slashes and accepts staging URL', () => {
    expect(
      resolveApiBaseUrl('https://asynex-backend-staging.onrender.com/api/v1///'),
    ).toBe('https://asynex-backend-staging.onrender.com/api/v1')
  })

  it('rejects invalid URLs', () => {
    expect(() => resolveApiBaseUrl('not-a-url')).toThrow()
  })
})

describe('AuthProvider & LoginPage', () => {
  beforeEach(() => {
    clearTokens()
    vi.restoreAllMocks()
  })

  it('blocks student accounts from logging into the staff web portal', async () => {
    vi.spyOn(authApi, 'loginWithPassword').mockResolvedValue({
      access: 'acc',
      refresh: 'ref',
      user: {
        id: 'u1',
        login_id: 'TEST_STUDENT_01',
        email: null,
        first_name: 'Test',
        last_name: 'Student',
        user_type: 'student',
        web_role: null,
        memberships: [],
        is_active: true,
        is_staff: false,
        last_login: null,
        created_at: '2026-12-01T00:00:00Z',
      },
    })

    const user = userEvent.setup()
    render(
      <ThemeProvider>
        <AuthProvider>
          <MemoryRouter initialEntries={['/login']}>
            <Routes>
              <Route path="/login" element={<LoginPage />} />
              <Route path="/dashboard" element={<div>Dashboard</div>} />
            </Routes>
          </MemoryRouter>
        </AuthProvider>
      </ThemeProvider>,
    )

    await user.type(screen.getByLabelText(/Login ID/i), 'TEST_STUDENT_01')
    await user.type(screen.getByLabelText(/Parol|Password/i), 'StrongPass123!')
    await user.click(screen.getByRole('button', { name: /Kirish|Sign in/i }))

    await waitFor(() => {
      expect(screen.getByRole('alert')).toBeInTheDocument()
    })
    expect(screen.queryByText('Dashboard')).not.toBeInTheDocument()
  })

  it('allows admin login and navigates to dashboard', async () => {
    vi.spyOn(authApi, 'loginWithPassword').mockResolvedValue({
      access: 'acc-admin',
      refresh: 'ref-admin',
      user: {
        id: 'u2',
        login_id: 'TEST_ADMIN_01',
        email: 'admin@asynex.local',
        first_name: 'Test',
        last_name: 'Admin',
        user_type: 'staff',
        web_role: 'admin',
        memberships: [
          {
            department_id: 'd1',
            department_code: 'ADMIN',
            department_name: 'University Administration',
          },
        ],
        is_active: true,
        is_staff: false,
        last_login: null,
        created_at: '2026-12-01T00:00:00Z',
      },
    })

    const user = userEvent.setup()
    render(
      <ThemeProvider>
        <AuthProvider>
          <MemoryRouter initialEntries={['/login']}>
            <Routes>
              <Route path="/login" element={<LoginPage />} />
              <Route path="/dashboard" element={<div>Dashboard Home</div>} />
              <Route element={<RoleGuard allowedRoles={['teacher']} />}>
                <Route path="/teacher" element={<div>Teacher Only</div>} />
              </Route>
            </Routes>
          </MemoryRouter>
        </AuthProvider>
      </ThemeProvider>,
    )

    await user.type(screen.getByLabelText(/Login ID/i), 'TEST_ADMIN_01')
    await user.type(screen.getByLabelText(/Parol|Password/i), 'StrongPass123!')
    await user.click(screen.getByRole('button', { name: /Kirish|Sign in/i }))

    await waitFor(() => {
      expect(screen.getByText('Dashboard Home')).toBeInTheDocument()
    })
  })
})
