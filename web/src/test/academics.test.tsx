import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { apiClient, ApiError } from '@/api/client'
import { clearTokens, setRefreshToken } from '@/api/tokenStorage'
import type { AuthUser } from '@/api/types'
import * as academicsApi from '@/features/academics/api/academicsApi'
import { AcademicManagementPage } from '@/features/academics/pages/AcademicManagementPage'
import * as authApi from '@/features/auth/api/authApi'
import { ProtectedRoute } from '@/features/auth/components/ProtectedRoute'
import { RoleGuard } from '@/features/auth/components/RoleGuard'
import { AuthProvider } from '@/features/auth/context/AuthProvider'
import * as staffTeachersApi from '@/features/staffTeachers/api/staffTeachersApi'
import i18n from '@/i18n'
import { ThemeProvider } from '@/lib/theme'

const TERM: academicsApi.AcademicTermItem = {
  id: 'term-1',
  name: 'Fall 2026',
  start_date: '2026-09-01',
  end_date: '2026-12-30',
  is_active: true,
  created_at: '2026-12-01T00:00:00Z',
}

const GROUP: academicsApi.AcademicGroupItem = {
  id: 'grp-1',
  code: 'SE-101',
  name: 'Software Eng 101',
  academic_term: 'term-1',
  academic_term_name: 'Fall 2026',
  is_active: true,
  created_at: '2026-12-01T00:00:00Z',
}

const SUBJECT: academicsApi.SubjectItem = {
  id: 'subj-1',
  code: 'CS101',
  name: 'Algorithms',
  credits: 6,
  is_active: true,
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
  academic_groups: [{ id: 'grp-1', code: 'SE-101', name: 'Software Eng 101' }],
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

const ASSIGNMENT: academicsApi.TeachingAssignmentItem = {
  id: 'assign-1',
  course_offering: 'off-1',
  course_offering_code: 'CS101-F26',
  teacher: 'tch-1',
  teacher_login_id: 'TCH_01',
  teacher_name: 'Dilnoza Karimova',
  is_active: true,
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

function mockBaseLists() {
  vi.spyOn(academicsApi, 'listAcademicTerms').mockResolvedValue({
    count: 1,
    next: null,
    previous: null,
    results: [TERM],
  })
  vi.spyOn(academicsApi, 'listAcademicGroups').mockResolvedValue({
    count: 1,
    next: null,
    previous: null,
    results: [GROUP],
  })
  vi.spyOn(academicsApi, 'listSubjects').mockResolvedValue({
    count: 1,
    next: null,
    previous: null,
    results: [SUBJECT],
  })
  vi.spyOn(academicsApi, 'listCourseOfferings').mockResolvedValue({
    count: 1,
    next: null,
    previous: null,
    results: [OFFERING],
  })
  vi.spyOn(academicsApi, 'listTeachingAssignments').mockResolvedValue({
    count: 1,
    next: null,
    previous: null,
    results: [ASSIGNMENT],
  })
  vi.spyOn(staffTeachersApi, 'listUsers').mockResolvedValue({
    count: 1,
    next: null,
    previous: null,
    results: [TEACHER],
  })
}

describe('Academic Management Integration', () => {
  beforeEach(async () => {
    vi.restoreAllMocks()
    clearTokens()
    localStorage.clear()
    sessionStorage.clear()
    await i18n.changeLanguage('en')
  })

  it('calls exact backend endpoints in academicsApi', async () => {
    const getSpy = vi.spyOn(apiClient, 'get').mockResolvedValue({ data: {} })
    const postSpy = vi.spyOn(apiClient, 'post').mockResolvedValue({ data: {} })
    const patchSpy = vi.spyOn(apiClient, 'patch').mockResolvedValue({ data: {} })
    const delSpy = vi.spyOn(apiClient, 'delete').mockResolvedValue({ data: {} })

    await academicsApi.listAcademicTerms({ page_size: 20 })
    expect(getSpy).toHaveBeenCalledWith('/academics/terms/', {
      params: { page_size: 20 },
    })

    await academicsApi.createAcademicGroup({
      code: 'SE-101',
      name: 'SE',
      academic_term: 't1',
    })
    expect(postSpy).toHaveBeenCalledWith('/academics/groups/', {
      code: 'SE-101',
      name: 'SE',
      academic_term: 't1',
    })

    await academicsApi.updateSubject('s1', { credits: 5 })
    expect(patchSpy).toHaveBeenCalledWith('/academics/subjects/s1/', {
      credits: 5,
    })

    await academicsApi.createCourseOffering({
      code: 'CS101-F26',
      subject: 's1',
      academic_term: 't1',
      academic_group_ids: ['g1'],
    })
    expect(postSpy).toHaveBeenCalledWith('/academics/course-offerings/', {
      code: 'CS101-F26',
      subject: 's1',
      academic_term: 't1',
      academic_group_ids: ['g1'],
    })

    await academicsApi.removeTeachingAssignment('a1')
    expect(delSpy).toHaveBeenCalledWith('/academics/teaching-assignments/a1/')
  })

  it('validates term dates and creates a term', async () => {
    mockBaseLists()
    const createSpy = vi
      .spyOn(academicsApi, 'createAcademicTerm')
      .mockResolvedValue(TERM)

    const user = userEvent.setup()
    renderWithProviders(<AcademicManagementPage />)

    expect(await screen.findByText('Fall 2026')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Create Term' }))
    await user.type(screen.getByLabelText(/Name/i), 'Spring 2027')
    await user.type(screen.getByLabelText(/Start Date/i), '2027-05-01')
    await user.type(screen.getByLabelText(/End Date/i), '2027-01-01')
    await user.click(screen.getByRole('button', { name: 'Save Changes' }))

    expect(
      await screen.findByText('End date cannot be earlier than start date'),
    ).toBeInTheDocument()
    expect(createSpy).not.toHaveBeenCalled()

    await user.clear(screen.getByLabelText(/End Date/i))
    await user.type(screen.getByLabelText(/End Date/i), '2027-06-01')
    await user.click(screen.getByRole('button', { name: 'Save Changes' }))

    await waitFor(() => {
      expect(createSpy.mock.calls[0]?.[0]).toEqual({
        name: 'Spring 2027',
        start_date: '2027-05-01',
        end_date: '2027-06-01',
      })
    })
  })

  it('switches tabs for Groups, Subjects, Offerings and assigns/removes Teaching Assignments', async () => {
    mockBaseLists()
    const assignSpy = vi
      .spyOn(academicsApi, 'createTeachingAssignment')
      .mockResolvedValue(ASSIGNMENT)
    const removeSpy = vi
      .spyOn(academicsApi, 'removeTeachingAssignment')
      .mockResolvedValue(undefined)

    const user = userEvent.setup()
    renderWithProviders(<AcademicManagementPage />)

    await user.click(screen.getByRole('button', { name: 'Groups' }))
    expect(await screen.findByText('SE-101')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Subjects' }))
    expect(await screen.findByText('CS101')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Course Offerings' }))
    expect(await screen.findByText('CS101-F26')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Teaching Assignments' }))
    expect((await screen.findAllByText('TCH_01')).length).toBeGreaterThan(0)

    await user.selectOptions(screen.getByLabelText('Course Offering'), 'off-1')
    await user.selectOptions(screen.getByLabelText('Teacher'), 'tch-1')
    await user.click(screen.getByRole('button', { name: 'Assign Teacher' }))
    await waitFor(() => {
      expect(assignSpy.mock.calls[0]?.[0]).toEqual({
        course_offering: 'off-1',
        teacher: 'tch-1',
      })
    })

    await user.click(screen.getByRole('button', { name: 'Remove CS101-F26 TCH_01' }))
    expect(
      await screen.findByText('Remove Teaching Assignment'),
    ).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Remove' }))
    await waitFor(() => {
      expect(removeSpy.mock.calls[0]?.[0]).toBe('assign-1')
    })
  })

  it('displays 403 API error and blocks non-admin roles via RoleGuard', async () => {
    mockBaseLists()
    vi.spyOn(academicsApi, 'listAcademicTerms').mockRejectedValue(
      new ApiError('Forbidden', 403, {}),
    )
    renderWithProviders(<AcademicManagementPage />)
    expect(
      await screen.findByText(
        'Administrator privileges are required for Academic Management.',
      ),
    ).toBeInTheDocument()

    vi.spyOn(authApi, 'fetchCurrentUser').mockResolvedValue(TEACHER)
    setRefreshToken('ref-token', true)

    renderWithProviders(
      <MemoryRouter initialEntries={['/dashboard/academics']}>
        <Routes>
          <Route element={<ProtectedRoute />}>
            <Route element={<RoleGuard allowedRoles={['admin']} />}>
              <Route
                path="/dashboard/academics"
                element={<AcademicManagementPage />}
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
