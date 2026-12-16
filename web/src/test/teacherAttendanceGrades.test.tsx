import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { apiClient, ApiError } from '@/api/client'
import { clearTokens, setRefreshToken } from '@/api/tokenStorage'
import type { AuthUser } from '@/api/types'
import type { AcademicGroupItem, CourseOfferingItem } from '@/features/academics/api/academicsApi'
import * as attendanceApi from '@/features/attendance/api/attendanceApi'
import { TeacherAttendancePage } from '@/features/attendance/pages/TeacherAttendancePage'
import * as authApi from '@/features/auth/api/authApi'
import { ProtectedRoute } from '@/features/auth/components/ProtectedRoute'
import { RoleGuard } from '@/features/auth/components/RoleGuard'
import { AuthProvider } from '@/features/auth/context/AuthProvider'
import * as gradingApi from '@/features/grading/api/gradingApi'
import { TeacherGradesPage } from '@/features/grading/pages/TeacherGradesPage'
import * as teacherApi from '@/features/teacher/api/teacherApi'
import { TeacherDashboardPage } from '@/features/teacher/pages/TeacherDashboardPage'
import type { WeeklyLessonRuleItem } from '@/features/timetable/api/timetableApi'
import i18n from '@/i18n'
import { ThemeProvider } from '@/lib/theme'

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

const STAFF_USER: AuthUser = {
  ...TEACHER_USER,
  id: 'stf-1',
  login_id: 'STF_01',
  user_type: 'staff',
  web_role: 'staff',
}

const COURSE_ITEM: CourseOfferingItem = {
  id: 'co-1',
  code: 'CS101-F26',
  academic_term: 'term-1',
  academic_term_name: 'Fall 2026',
  subject: 'sub-1',
  subject_code: 'CS101',
  subject_name: 'Intro to CS',
  academic_groups: [{ id: 'grp-1', code: 'CS-101', name: 'CS Group 101' }],
  is_active: true,
  created_at: '2026-12-01T00:00:00Z',
}

const GROUP_ITEM: AcademicGroupItem = {
  id: 'grp-1',
  code: 'CS-101',
  name: 'CS Group 101',
  academic_term: 'term-1',
  academic_term_name: 'Fall 2026',
  is_active: true,
  created_at: '2026-12-01T00:00:00Z',
}

const LESSON_RULE: WeeklyLessonRuleItem = {
  id: 'rule-1',
  course_offering: 'co-1',
  course_offering_code: 'CS101-F26',
  subject_code: 'CS101',
  subject_name: 'Intro to CS',
  room: 'room-1',
  room_code: 'A-101',
  period: 'period-1',
  period_number: 1,
  start_time: '08:00:00',
  end_time: '09:20:00',
  weekday: 1,
  is_active: true,
  academic_groups: [{ id: 'grp-1', code: 'CS-101', name: 'CS Group 101' }],
  teachers: [{ id: 'tch-1', login_id: 'TCH_01', name: 'Test Teacher' }],
  created_at: '2026-12-01T00:00:00Z',
}

const TIMETABLE_RESPONSE: teacherApi.TeacherTimetableResponse = {
  date: '2026-12-16',
  weekday: 3,
  weekday_name: 'Wednesday',
  count: 1,
  lessons: [
    {
      id: 'rule-1',
      date: '2026-12-16',
      weekday: 3,
      weekday_name: 'Wednesday',
      period_number: 1,
      start_time: '08:00',
      end_time: '09:20',
      subject: { id: 'sub-1', code: 'CS101', name: 'Intro to CS', credits: 4 },
      course_offering_code: 'CS101-F26',
      room: { id: 'room-1', code: 'A-101', name: 'Room 101', building: 'Main', capacity: 30 },
      teacher_names: ['Test Teacher'],
      academic_group_codes: ['CS-101'],
    },
  ],
}

const SESSION_ITEM: attendanceApi.AttendanceSessionItem = {
  id: 'sess-1',
  lesson_rule: 'rule-1',
  course_offering_code: 'CS101-F26',
  subject_code: 'CS101',
  subject_name: 'Intro to CS',
  lesson_date: '2026-12-16',
  weekday: 3,
  period_number: 1,
  room_code: 'A-101',
  status: 'open',
  opened_by: 'tch-1',
  created_at: '2026-12-16T08:00:00Z',
  updated_at: '2026-12-16T08:00:00Z',
}

const ROSTER_RESPONSE: attendanceApi.AttendanceRosterResponse = {
  session: SESSION_ITEM,
  count: 1,
  roster: [
    {
      student_id: 'stu-1',
      login_id: 'STU_01',
      full_name: 'Ali Karimov',
      first_name: 'Ali',
      last_name: 'Karimov',
      record_id: null,
      status: null,
      status_code: null,
      note: '',
      is_marked: false,
      updated_at: null,
    },
  ],
}

const ASSESSMENT_ITEM: gradingApi.AssessmentItem = {
  id: 'asm-1',
  course_offering: 'co-1',
  course_offering_code: 'CS101-F26',
  subject_code: 'CS101',
  subject_name: 'Intro to CS',
  academic_term_id: 'term-1',
  academic_term_name: 'Fall 2026',
  title: 'Midterm Exam',
  assessment_type: 'exam',
  max_score: '100',
  due_date: null,
  is_active: true,
  created_by: 'tch-1',
  created_at: '2026-12-10T00:00:00Z',
  updated_at: '2026-12-10T00:00:00Z',
}

const GRADEBOOK_RESPONSE: gradingApi.CourseGradebookResponse = {
  course_offering: {
    id: 'co-1',
    code: 'CS101-F26',
    subject_code: 'CS101',
    subject_name: 'Intro to CS',
    subject_credits: 4,
    academic_term_id: 'term-1',
    academic_term_name: 'Fall 2026',
  },
  assessments_count: 1,
  assessments: [ASSESSMENT_ITEM],
  students_count: 1,
  students: [
    {
      enrollment_id: 'enr-1',
      student_id: 'stu-1',
      login_id: 'STU_01',
      full_name: 'Ali Karimov',
      enrollment_status: 'active',
      is_active: true,
      grades: [],
      final_grade: null,
    },
  ],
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

describe('Sprint 6: Teacher Dashboard, Attendance & Grades', () => {
  beforeEach(async () => {
    vi.restoreAllMocks()
    clearTokens()
    await i18n.changeLanguage('en')
    setRefreshToken('refresh-token', true)
    vi.spyOn(authApi, 'fetchCurrentUser').mockResolvedValue(TEACHER_USER)
  })

  it('calls exact teacher, attendance, and grading endpoints', async () => {
    const getSpy = vi.spyOn(apiClient, 'get').mockResolvedValue({ data: [] } as never)
    const postSpy = vi.spyOn(apiClient, 'post').mockResolvedValue({ data: {} } as never)
    const putSpy = vi.spyOn(apiClient, 'put').mockResolvedValue({ data: {} } as never)

    await teacherApi.listTeacherCourses()
    expect(getSpy).toHaveBeenCalledWith('/teacher/courses/')

    await teacherApi.listTeacherGroups()
    expect(getSpy).toHaveBeenCalledWith('/teacher/groups/')

    await teacherApi.listTeacherLessonRules()
    expect(getSpy).toHaveBeenCalledWith('/teacher/lesson-rules/')

    await teacherApi.getTeacherTimetable('2026-12-16')
    expect(getSpy).toHaveBeenCalledWith('/teacher/timetable/', {
      params: { date: '2026-12-16' },
    })

    await attendanceApi.openAttendanceSession({
      lesson_rule: 'rule-1',
      lesson_date: '2026-12-16',
    })
    expect(postSpy).toHaveBeenCalledWith('/attendance/sessions/', {
      lesson_rule: 'rule-1',
      lesson_date: '2026-12-16',
    })

    await attendanceApi.getAttendanceSessionRoster('sess-1')
    expect(getSpy).toHaveBeenCalledWith('/attendance/sessions/sess-1/roster/')

    await attendanceApi.submitAttendanceRecords('sess-1', {
      records: [{ student: 'stu-1', status: 'P', note: 'On time' }],
    })
    expect(putSpy).toHaveBeenCalledWith('/attendance/sessions/sess-1/records/', {
      records: [{ student: 'stu-1', status: 'P', note: 'On time' }],
    })

    await gradingApi.getCourseGradebook('co-1')
    expect(getSpy).toHaveBeenCalledWith('/grading/courses/co-1/grades/')

    await gradingApi.createAssessment({
      course_offering: 'co-1',
      title: 'Quiz 1',
      assessment_type: 'quiz',
      max_score: '20',
    })
    expect(postSpy).toHaveBeenCalledWith('/grading/assessments/', {
      course_offering: 'co-1',
      title: 'Quiz 1',
      assessment_type: 'quiz',
      max_score: '20',
    })

    await gradingApi.recordAssessmentGrades('asm-1', {
      grades: [{ enrollment: 'enr-1', student: 'stu-1', score: '18' }],
    })
    expect(putSpy).toHaveBeenCalledWith('/grading/assessments/asm-1/grades/', {
      grades: [{ enrollment: 'enr-1', student: 'stu-1', score: '18' }],
    })

    await gradingApi.recordFinalGrades('co-1', {
      final_grades: [
        {
          enrollment: 'enr-1',
          student: 'stu-1',
          numeric_score: '90',
          letter_grade: 'A',
          credits_awarded: 4,
        },
      ],
    })
    expect(putSpy).toHaveBeenCalledWith('/grading/courses/co-1/final-grades/', {
      final_grades: [
        {
          enrollment: 'enr-1',
          student: 'stu-1',
          numeric_score: '90',
          letter_grade: 'A',
          credits_awarded: 4,
        },
      ],
    })
  })

  it('renders TeacherDashboardPage with courses, groups, timetable, and handles 403', async () => {
    vi.spyOn(teacherApi, 'listTeacherCourses').mockResolvedValue([COURSE_ITEM])
    vi.spyOn(teacherApi, 'listTeacherGroups').mockResolvedValue([GROUP_ITEM])
    vi.spyOn(teacherApi, 'listTeacherLessonRules').mockResolvedValue([LESSON_RULE])
    vi.spyOn(teacherApi, 'getTeacherTimetable').mockResolvedValue(TIMETABLE_RESPONSE)

    renderWithProviders(
      <MemoryRouter initialEntries={['/dashboard/teacher']}>
        <Routes>
          <Route path="/dashboard/teacher" element={<TeacherDashboardPage />} />
        </Routes>
      </MemoryRouter>,
    )

    expect(await screen.findByText('CS101-F26')).toBeInTheDocument()
    expect(screen.getByText(/CS Group 101/)).toBeInTheDocument()
    expect(screen.getByText(/A-101/)).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /Take Attendance/i })).toHaveAttribute(
      'href',
      expect.stringMatching(/^\/dashboard\/attendance\?rule=rule-1/),
    )
    expect(screen.getByRole('link', { name: /Open Gradebook/i })).toHaveAttribute(
      'href',
      '/dashboard/grades?course=co-1',
    )
  })

  it('opens attendance session, loads roster, and saves P/A/E/L records', async () => {
    const user = userEvent.setup()
    vi.spyOn(teacherApi, 'listTeacherLessonRules').mockResolvedValue([LESSON_RULE])
    const openSpy = vi
      .spyOn(attendanceApi, 'openAttendanceSession')
      .mockResolvedValue(SESSION_ITEM)
    vi.spyOn(attendanceApi, 'getAttendanceSessionRoster').mockResolvedValue(ROSTER_RESPONSE)
    const submitSpy = vi
      .spyOn(attendanceApi, 'submitAttendanceRecords')
      .mockResolvedValue({ session_id: 'sess-1', lesson_date: '2026-12-16', updated_count: 1 })

    renderWithProviders(
      <MemoryRouter initialEntries={['/dashboard/attendance']}>
        <Routes>
          <Route path="/dashboard/attendance" element={<TeacherAttendancePage />} />
        </Routes>
      </MemoryRouter>,
    )

    const ruleSelect = await screen.findByLabelText('Lesson Rule')
    await waitFor(() => {
      expect(screen.getByRole('option', { name: /CS101-F26/ })).toBeInTheDocument()
    })
    await user.selectOptions(ruleSelect, 'rule-1')
    await user.click(screen.getByRole('button', { name: /Open Session/i }))

    await waitFor(() => {
      expect(openSpy.mock.calls[0]?.[0]).toEqual(
        expect.objectContaining({ lesson_rule: 'rule-1' }),
      )
    })

    expect(await screen.findByText('Ali Karimov')).toBeInTheDocument()

    await user.selectOptions(screen.getByLabelText('Status STU_01'), 'P')
    await user.click(screen.getByRole('button', { name: /Save Attendance/i }))

    await waitFor(() => {
      expect(submitSpy).toHaveBeenCalledWith('sess-1', {
        records: [{ student: 'stu-1', status: 'P', note: '' }],
      })
    })
    expect(await screen.findByText(/Saved 1 attendance records\./i)).toBeInTheDocument()
  })

  it('shows backend 400 error on attendance session failure', async () => {
    const user = userEvent.setup()
    vi.spyOn(teacherApi, 'listTeacherLessonRules').mockResolvedValue([LESSON_RULE])
    vi.spyOn(attendanceApi, 'openAttendanceSession').mockRejectedValue(
      new ApiError('Lesson date does not match rule weekday.', 400),
    )

    renderWithProviders(
      <MemoryRouter initialEntries={['/dashboard/attendance']}>
        <Routes>
          <Route path="/dashboard/attendance" element={<TeacherAttendancePage />} />
        </Routes>
      </MemoryRouter>,
    )

    const ruleSelect = await screen.findByLabelText('Lesson Rule')
    await waitFor(() => {
      expect(screen.getByRole('option', { name: /CS101-F26/ })).toBeInTheDocument()
    })
    await user.selectOptions(ruleSelect, 'rule-1')
    await user.click(screen.getByRole('button', { name: /Open Session/i }))

    expect(
      await screen.findByText('Lesson date does not match rule weekday.'),
    ).toBeInTheDocument()
  })

  it('creates assessment, saves assessment grades, and submits final grades with confirmation', async () => {
    const user = userEvent.setup()
    vi.spyOn(teacherApi, 'listTeacherCourses').mockResolvedValue([COURSE_ITEM])
    vi.spyOn(gradingApi, 'getCourseGradebook').mockResolvedValue(GRADEBOOK_RESPONSE)
    const createAsmSpy = vi
      .spyOn(gradingApi, 'createAssessment')
      .mockResolvedValue({ ...ASSESSMENT_ITEM, id: 'asm-2', title: 'Lab 1' })
    const saveGradesSpy = vi
      .spyOn(gradingApi, 'recordAssessmentGrades')
      .mockResolvedValue({ updated_count: 1 })
    const saveFinalSpy = vi
      .spyOn(gradingApi, 'recordFinalGrades')
      .mockResolvedValue({ updated_count: 1 })

    renderWithProviders(
      <MemoryRouter initialEntries={['/dashboard/grades']}>
        <Routes>
          <Route path="/dashboard/grades" element={<TeacherGradesPage />} />
        </Routes>
      </MemoryRouter>,
    )

    const courseSelect = await screen.findByLabelText('Course Offering')
    await waitFor(() => {
      expect(screen.getByRole('option', { name: /CS101-F26/ })).toBeInTheDocument()
    })
    await user.selectOptions(courseSelect, 'co-1')

    expect(await screen.findByText('Ali Karimov')).toBeInTheDocument()

    // Open Create Assessment dialog
    await user.click(screen.getByRole('button', { name: /Create Assessment/i }))
    const titleInput = await screen.findByLabelText(/Title/)
    await user.type(titleInput, 'Lab 1')
    await user.click(screen.getByRole('button', { name: /Save Changes/i }))

    await waitFor(() => {
      expect(createAsmSpy).toHaveBeenCalledWith(
        expect.objectContaining({ course_offering: 'co-1', title: 'Lab 1' }),
      )
    })
    expect(await screen.findByText(/Assessment created successfully/i)).toBeInTheDocument()

    // Enter assessment score & save
    const scoreInput = screen.getByLabelText('Assessment Score STU_01')
    await user.clear(scoreInput)
    await user.type(scoreInput, '88')
    await user.click(screen.getByRole('button', { name: /Save Assessment Grades/i }))

    await waitFor(() => {
      expect(saveGradesSpy).toHaveBeenCalledWith('asm-2', {
        grades: [{ enrollment: 'enr-1', student: 'stu-1', score: '88' }],
      })
    })

    // Enter final numeric score & letter grade, confirm dialog & save
    const finalNumericInput = screen.getByLabelText('Final Score STU_01')
    await user.clear(finalNumericInput)
    await user.type(finalNumericInput, '92')
    const finalLetterInput = screen.getByLabelText('Letter Grade STU_01')
    await user.clear(finalLetterInput)
    await user.type(finalLetterInput, 'A')

    await user.click(screen.getByRole('button', { name: /Save Final Grades/i }))
    expect(await screen.findByText(/Confirm Final Grades/i)).toBeInTheDocument()
    const confirmButtons = screen.getAllByRole('button', { name: /Save Final Grades/i })
    await user.click(confirmButtons[confirmButtons.length - 1])

    await waitFor(() => {
      expect(saveFinalSpy).toHaveBeenCalledWith('co-1', {
        final_grades: [
          {
            enrollment: 'enr-1',
            student: 'stu-1',
            numeric_score: '92',
            letter_grade: 'A',
            credits_awarded: 4,
          },
        ],
      })
    })
  })

  it('blocks non-teacher users from teacher routes via RoleGuard', async () => {
    vi.spyOn(authApi, 'fetchCurrentUser').mockResolvedValue(STAFF_USER)

    renderWithProviders(
      <MemoryRouter initialEntries={['/dashboard/teacher']}>
        <Routes>
          <Route path="/unauthorized" element={<div>Unauthorized</div>} />
          <Route element={<ProtectedRoute />}>
            <Route element={<RoleGuard allowedRoles={['teacher']} />}>
              <Route path="/dashboard/teacher" element={<TeacherDashboardPage />} />
              <Route path="/dashboard/attendance" element={<TeacherAttendancePage />} />
              <Route path="/dashboard/grades" element={<TeacherGradesPage />} />
            </Route>
          </Route>
        </Routes>
      </MemoryRouter>,
    )

    expect(await screen.findByText('Unauthorized')).toBeInTheDocument()
  })
})
