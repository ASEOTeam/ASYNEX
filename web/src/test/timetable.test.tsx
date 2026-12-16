import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { apiClient, ApiError } from '@/api/client'
import { clearTokens, setRefreshToken } from '@/api/tokenStorage'
import type { AuthUser } from '@/api/types'
import * as academicsApi from '@/features/academics/api/academicsApi'
import * as authApi from '@/features/auth/api/authApi'
import { ProtectedRoute } from '@/features/auth/components/ProtectedRoute'
import { RoleGuard } from '@/features/auth/components/RoleGuard'
import { AuthProvider } from '@/features/auth/context/AuthProvider'
import * as staffTeachersApi from '@/features/staffTeachers/api/staffTeachersApi'
import * as timetableApi from '@/features/timetable/api/timetableApi'
import { TimetableManagementPage } from '@/features/timetable/pages/TimetableManagementPage'
import i18n from '@/i18n'
import { ThemeProvider } from '@/lib/theme'

const ROOM: timetableApi.RoomItem = {
  id: 'room-1',
  code: 'A-101',
  name: 'Room 101',
  building: 'Main',
  capacity: 40,
  is_active: true,
  created_at: '2026-12-01T00:00:00Z',
}

const SCHEDULE: timetableApi.BellScheduleItem = {
  id: 'sched-1',
  name: 'Main Bell Schedule',
  academic_term: null,
  is_active: true,
  periods: [
    {
      id: 'per-1',
      period_number: 1,
      start_time: '08:00:00',
      end_time: '09:20:00',
    },
  ],
  created_at: '2026-12-01T00:00:00Z',
}

const OFFERING: academicsApi.CourseOfferingItem = {
  id: 'off-1',
  code: 'CS101-F26',
  subject: 'subj-1',
  subject_code: 'CS101',
  subject_name: 'Algorithms',
  academic_term: 'term-1',
  academic_term_name: 'Fall 2026',
  academic_groups: [{ id: 'grp-1', code: 'SE-101', name: 'SE 101' }],
  is_active: true,
  created_at: '2026-12-01T00:00:00Z',
}

const GROUP: academicsApi.AcademicGroupItem = {
  id: 'grp-1',
  code: 'SE-101',
  name: 'SE 101',
  academic_term: 'term-1',
  academic_term_name: 'Fall 2026',
  is_active: true,
  created_at: '2026-12-01T00:00:00Z',
}

const TEACHER: AuthUser = {
  id: 'tch-1',
  login_id: 'TCH_01',
  email: null,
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

const RULE: timetableApi.WeeklyLessonRuleItem = {
  id: 'rule-1',
  course_offering: 'off-1',
  course_offering_code: 'CS101-F26',
  subject_code: 'CS101',
  subject_name: 'Algorithms',
  room: 'room-1',
  room_code: 'A-101',
  period: 'per-1',
  period_number: 1,
  weekday: 1,
  start_time: '08:00:00',
  end_time: '09:20:00',
  is_active: true,
  academic_groups: [{ id: 'grp-1', code: 'SE-101', name: 'SE 101' }],
  teachers: [{ id: 'tch-1', login_id: 'TCH_01', name: 'Dilnoza Karimova' }],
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

function mockTimetableData() {
  vi.spyOn(timetableApi, 'listRooms').mockResolvedValue({
    count: 1,
    next: null,
    previous: null,
    results: [ROOM],
  })
  vi.spyOn(timetableApi, 'listBellSchedules').mockResolvedValue({
    count: 1,
    next: null,
    previous: null,
    results: [SCHEDULE],
  })
  vi.spyOn(timetableApi, 'listLessonRules').mockResolvedValue({
    count: 1,
    next: null,
    previous: null,
    results: [RULE],
  })
  vi.spyOn(academicsApi, 'listCourseOfferings').mockResolvedValue({
    count: 1,
    next: null,
    previous: null,
    results: [OFFERING],
  })
  vi.spyOn(academicsApi, 'listAcademicGroups').mockResolvedValue({
    count: 1,
    next: null,
    previous: null,
    results: [GROUP],
  })
  vi.spyOn(staffTeachersApi, 'listUsers').mockResolvedValue({
    count: 1,
    next: null,
    previous: null,
    results: [TEACHER],
  })
}

describe('Timetable Administration Integration', () => {
  beforeEach(async () => {
    vi.restoreAllMocks()
    clearTokens()
    localStorage.clear()
    sessionStorage.clear()
    await i18n.changeLanguage('en')
  })

  it('calls exact backend endpoints in timetableApi', async () => {
    const getSpy = vi.spyOn(apiClient, 'get').mockResolvedValue({ data: {} })
    const postSpy = vi.spyOn(apiClient, 'post').mockResolvedValue({ data: {} })
    const patchSpy = vi.spyOn(apiClient, 'patch').mockResolvedValue({ data: {} })
    const delSpy = vi.spyOn(apiClient, 'delete').mockResolvedValue({ data: {} })

    await timetableApi.listRooms({ search: 'A-101' })
    expect(getSpy).toHaveBeenCalledWith('/timetable/rooms/', {
      params: { search: 'A-101' },
    })

    await timetableApi.createBellSchedule({ name: 'Main' })
    expect(postSpy).toHaveBeenCalledWith('/timetable/bell-schedules/', {
      name: 'Main',
    })

    await timetableApi.createLessonRule({
      course_offering: 'off-1',
      room: 'room-1',
      period: 'per-1',
      weekday: 1,
    })
    expect(postSpy).toHaveBeenCalledWith('/timetable/lesson-rules/', {
      course_offering: 'off-1',
      room: 'room-1',
      period: 'per-1',
      weekday: 1,
    })

    await timetableApi.updateRoom('r1', { capacity: 50 })
    expect(patchSpy).toHaveBeenCalledWith('/timetable/rooms/r1/', {
      capacity: 50,
    })

    await timetableApi.deleteLessonRule('rule-1')
    expect(delSpy).toHaveBeenCalledWith('/timetable/lesson-rules/rule-1/')
  })

  it('renders Weekly Timetable with 08:00 lesson and Bell Schedules tab', async () => {
    mockTimetableData()
    const user = userEvent.setup()
    renderWithProviders(<TimetableManagementPage />)

    expect(await screen.findByText('Monday')).toBeInTheDocument()
    expect(screen.getByText('08:00–09:20')).toBeInTheDocument()
    expect(screen.getByText('CS101 — Algorithms')).toBeInTheDocument()
    expect(screen.getByText('A-101')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Bell Schedules' }))
    expect(await screen.findByText('Main Bell Schedule')).toBeInTheDocument()
    expect(screen.getByText('08:00 – 09:20')).toBeInTheDocument()
  })

  it('handles 400 conflict errors on lesson rule creation and deletes rule with confirmation', async () => {
    mockTimetableData()
    const createRuleSpy = vi
      .spyOn(timetableApi, 'createLessonRule')
      .mockRejectedValueOnce(
        new ApiError(
          'Room already has an active lesson at this weekday and period.',
          400,
          {},
        ),
      )
    const deleteRuleSpy = vi
      .spyOn(timetableApi, 'deleteLessonRule')
      .mockResolvedValue(undefined)

    const user = userEvent.setup()
    renderWithProviders(<TimetableManagementPage />)

    await user.click(screen.getByRole('button', { name: 'Lesson Rules' }))
    expect(await screen.findByText('CS101-F26')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Create Lesson Rule' }))
    await user.selectOptions(screen.getByLabelText(/Course Offering/i), 'off-1')
    await user.selectOptions(screen.getByLabelText(/^Room \*/i), 'room-1')
    await user.selectOptions(screen.getByLabelText(/^Period/i), 'per-1')
    await user.click(screen.getByRole('button', { name: 'Save Changes' }))

    expect(
      await screen.findByText(
        'Room already has an active lesson at this weekday and period.',
      ),
    ).toBeInTheDocument()
    expect(createRuleSpy).toHaveBeenCalledTimes(1)

    await user.click(screen.getByRole('button', { name: 'Cancel' }))
    await user.click(screen.getByRole('button', { name: 'Remove CS101-F26' }))
    expect(
      await screen.findByText('Deactivate Lesson Rule'),
    ).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Remove' }))

    await waitFor(() => {
      expect(deleteRuleSpy.mock.calls[0]?.[0]).toBe('rule-1')
    })
  })

  it('displays 403 API error and blocks non-admin roles via RoleGuard', async () => {
    mockTimetableData()
    vi.spyOn(timetableApi, 'listLessonRules').mockRejectedValue(
      new ApiError('Forbidden', 403, {}),
    )
    renderWithProviders(<TimetableManagementPage />)
    expect(
      await screen.findByText(
        'Administrator privileges are required for Timetable Administration.',
      ),
    ).toBeInTheDocument()

    vi.spyOn(authApi, 'fetchCurrentUser').mockResolvedValue(TEACHER)
    setRefreshToken('ref-token', true)

    renderWithProviders(
      <MemoryRouter initialEntries={['/dashboard/timetable']}>
        <Routes>
          <Route element={<ProtectedRoute />}>
            <Route element={<RoleGuard allowedRoles={['admin']} />}>
              <Route
                path="/dashboard/timetable"
                element={<TimetableManagementPage />}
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
