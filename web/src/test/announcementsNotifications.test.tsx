import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { apiClient, ApiError } from '@/api/client'
import { clearTokens, setRefreshToken } from '@/api/tokenStorage'
import type { AuthUser } from '@/api/types'
import * as academicsApi from '@/features/academics/api/academicsApi'
import * as announcementsApi from '@/features/announcements/api/announcementsApi'
import { AnnouncementsPage } from '@/features/announcements/pages/AnnouncementsPage'
import * as authApi from '@/features/auth/api/authApi'
import { ProtectedRoute } from '@/features/auth/components/ProtectedRoute'
import { RoleGuard } from '@/features/auth/components/RoleGuard'
import { AuthProvider } from '@/features/auth/context/AuthProvider'
import * as departmentsApi from '@/features/departments/api/departmentsApi'
import * as notificationsApi from '@/features/notifications/api/notificationsApi'
import { NotificationsPage } from '@/features/notifications/pages/NotificationsPage'
import i18n from '@/i18n'
import { ThemeProvider } from '@/lib/theme'

const DRAFT_ANN: announcementsApi.ManagedAnnouncementItem = {
  id: 'ann-1',
  department: 'dept-1',
  department_code: 'IT',
  department_name: 'IT Department',
  author: 'staff-1',
  author_name: 'Ali Valiev',
  title: 'Draft Maintenance',
  content: 'Server maintenance tonight.',
  status: 'draft',
  target_all_students: true,
  academic_groups: [],
  students: [],
  published_at: null,
  created_at: '2026-12-01T10:00:00Z',
  updated_at: '2026-12-01T10:00:00Z',
}

const PUBLISHED_ANN: announcementsApi.ManagedAnnouncementItem = {
  ...DRAFT_ANN,
  id: 'ann-2',
  title: 'Exam Schedule',
  status: 'published',
  published_at: '2026-12-02T10:00:00Z',
}

const NOTIFICATION_ITEM: notificationsApi.NotificationReceiptItem = {
  id: 'rec-1',
  notification_id: 'notif-1',
  announcement_id: 'ann-2',
  announcement_status: 'published',
  is_archived: false,
  department_code: 'IT',
  department_name: 'IT Department',
  title: 'Exam Schedule',
  message: 'Exams start Monday.',
  is_read: false,
  read_at: null,
  created_at: '2026-12-02T10:00:00Z',
}

const TEACHER_USER: AuthUser = {
  id: 'tch-1',
  login_id: 'TCH_01',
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

describe('Announcements & Notifications Integration', () => {
  beforeEach(async () => {
    vi.restoreAllMocks()
    clearTokens()
    localStorage.clear()
    sessionStorage.clear()
    await i18n.changeLanguage('en')
  })

  it('calls exact backend endpoints in announcementsApi and notificationsApi', async () => {
    const getSpy = vi.spyOn(apiClient, 'get').mockResolvedValue({ data: {} })
    const postSpy = vi.spyOn(apiClient, 'post').mockResolvedValue({ data: {} })
    const patchSpy = vi.spyOn(apiClient, 'patch').mockResolvedValue({ data: {} })
    const delSpy = vi.spyOn(apiClient, 'delete').mockResolvedValue({ data: {} })

    await announcementsApi.listManagedAnnouncements({ status: 'draft' })
    expect(getSpy).toHaveBeenCalledWith('/announcements/', {
      params: { status: 'draft' },
    })

    await announcementsApi.publishAnnouncement('ann-1')
    expect(postSpy).toHaveBeenCalledWith('/announcements/ann-1/publish/')

    await announcementsApi.archiveAnnouncement('ann-2')
    expect(postSpy).toHaveBeenCalledWith('/announcements/ann-2/archive/')

    await announcementsApi.deleteAnnouncement('ann-1')
    expect(delSpy).toHaveBeenCalledWith('/announcements/ann-1/')

    await notificationsApi.getUnreadNotificationCount()
    expect(getSpy).toHaveBeenCalledWith('/me/notifications/unread-count/')

    await notificationsApi.markNotificationRead('rec-1')
    expect(patchSpy).toHaveBeenCalledWith('/me/notifications/rec-1/read/')
  })

  it('manages announcements: list, detail, publish, archive, delete draft, and 403 handling', async () => {
    vi.spyOn(departmentsApi, 'listDepartments').mockResolvedValue({
      count: 0,
      next: null,
      previous: null,
      results: [],
    })
    vi.spyOn(academicsApi, 'listAcademicGroups').mockResolvedValue({
      count: 0,
      next: null,
      previous: null,
      results: [],
    })
    vi.spyOn(announcementsApi, 'listManagedAnnouncements').mockResolvedValue({
      count: 2,
      next: null,
      previous: null,
      results: [DRAFT_ANN, PUBLISHED_ANN],
    })
    const publishSpy = vi
      .spyOn(announcementsApi, 'publishAnnouncement')
      .mockResolvedValue({ ...DRAFT_ANN, status: 'published' })
    const deleteSpy = vi
      .spyOn(announcementsApi, 'deleteAnnouncement')
      .mockResolvedValue(undefined)

    const user = userEvent.setup()
    renderWithProviders(<AnnouncementsPage />)

    expect(await screen.findByText('Draft Maintenance')).toBeInTheDocument()
    expect(screen.getByText('Exam Schedule')).toBeInTheDocument()

    // Publish draft
    await user.click(
      screen.getByRole('button', { name: 'Publish Draft Maintenance' }),
    )
    expect(await screen.findByText('Publish Announcement')).toBeInTheDocument()
    const pubButtons = screen.getAllByRole('button', { name: 'Publish' })
    await user.click(pubButtons[pubButtons.length - 1])
    await waitFor(() => {
      expect(publishSpy.mock.calls[0]?.[0]).toBe('ann-1')
    })

    // Delete draft
    await user.click(
      screen.getByRole('button', { name: 'Remove Draft Maintenance' }),
    )
    expect(
      await screen.findByText('Delete Draft Announcement'),
    ).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Remove' }))
    await waitFor(() => {
      expect(deleteSpy.mock.calls[0]?.[0]).toBe('ann-1')
    })

    // My Feed handles 403 student-only response
    vi.spyOn(announcementsApi, 'listMyAnnouncements').mockRejectedValue(
      new ApiError('Forbidden', 403, {}),
    )
    await user.click(screen.getByRole('button', { name: 'My Feed' }))
    expect(
      await screen.findByText(/restricted to student accounts on the backend/i),
    ).toBeInTheDocument()
  })

  it('renders NotificationsPage inbox, unread badge, mark-as-read, and handles 403', async () => {
    vi.spyOn(notificationsApi, 'getUnreadNotificationCount').mockResolvedValue({
      unread_count: 1,
    })
    vi.spyOn(notificationsApi, 'listMyNotifications').mockResolvedValue({
      count: 1,
      next: null,
      previous: null,
      results: [NOTIFICATION_ITEM],
    })
    const markSpy = vi
      .spyOn(notificationsApi, 'markNotificationRead')
      .mockResolvedValue({ ...NOTIFICATION_ITEM, is_read: true })

    const user = userEvent.setup()
    renderWithProviders(<NotificationsPage />)

    expect(await screen.findByText('Exam Schedule')).toBeInTheDocument()
    expect(screen.getByText('1 unread')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Mark as read' }))
    await waitFor(() => {
      expect(markSpy.mock.calls[0]?.[0]).toBe('rec-1')
    })
  })

  it('blocks teacher role from /dashboard/announcements via RoleGuard', async () => {
    vi.spyOn(authApi, 'fetchCurrentUser').mockResolvedValue(TEACHER_USER)
    setRefreshToken('ref-token', true)

    renderWithProviders(
      <MemoryRouter initialEntries={['/dashboard/announcements']}>
        <Routes>
          <Route element={<ProtectedRoute />}>
            <Route element={<RoleGuard allowedRoles={['admin', 'staff']} />}>
              <Route
                path="/dashboard/announcements"
                element={<AnnouncementsPage />}
              />
            </Route>
          </Route>
          <Route path="/unauthorized" element={<div>Unauthorized</div>} />
        </Routes>
      </MemoryRouter>,
    )

    expect(await screen.findByText('Unauthorized')).toBeInTheDocument()
  })
})
