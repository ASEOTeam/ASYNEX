import { apiClient } from '@/api/client'
import type {
  AcademicGroupItem,
  CourseOfferingItem,
} from '@/features/academics/api/academicsApi'
import type { WeeklyLessonRuleItem } from '@/features/timetable/api/timetableApi'

export interface TeacherTimetableLesson {
  id: string
  date: string
  weekday: number
  weekday_name: string
  period_number: number
  start_time: string
  end_time: string
  subject: {
    id: string
    code: string
    name: string
    credits: number
  }
  course_offering_code: string
  room: {
    id: string
    code: string
    name: string
    building: string
    capacity: number
  }
  teacher_names: string[]
  academic_group_codes: string[]
}

export interface TeacherTimetableResponse {
  date: string
  weekday: number
  weekday_name: string
  count: number
  lessons: TeacherTimetableLesson[]
}

export async function listTeacherCourses(): Promise<CourseOfferingItem[]> {
  const response = await apiClient.get<CourseOfferingItem[]>('/teacher/courses/')
  return response.data
}

export async function listTeacherGroups(): Promise<AcademicGroupItem[]> {
  const response = await apiClient.get<AcademicGroupItem[]>('/teacher/groups/')
  return response.data
}

export async function listTeacherLessonRules(): Promise<WeeklyLessonRuleItem[]> {
  const response = await apiClient.get<WeeklyLessonRuleItem[]>(
    '/teacher/lesson-rules/',
  )
  return response.data
}

export async function getTeacherTimetable(
  date?: string,
): Promise<TeacherTimetableResponse> {
  const response = await apiClient.get<TeacherTimetableResponse>(
    '/teacher/timetable/',
    { params: date ? { date } : undefined },
  )
  return response.data
}
