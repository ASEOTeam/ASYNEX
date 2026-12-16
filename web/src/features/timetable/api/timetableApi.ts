import { apiClient } from '@/api/client'
import type { PaginatedResponse } from '@/features/staffTeachers/api/staffTeachersApi'

export interface RoomItem {
  id: string
  code: string
  name: string
  building: string
  capacity: number
  is_active: boolean
  created_at: string
}

export interface BellSchedulePeriodItem {
  id: string
  period_number: number
  start_time: string
  end_time: string
}

export interface BellScheduleItem {
  id: string
  name: string
  academic_term: string | null
  is_active: boolean
  periods: BellSchedulePeriodItem[]
  created_at: string
}

export interface LessonGroupSummary {
  id: string
  code: string
  name: string
}

export interface LessonTeacherSummary {
  id: string
  login_id: string
  name: string
}

export interface WeeklyLessonRuleItem {
  id: string
  course_offering: string
  course_offering_code: string
  subject_code: string
  subject_name: string
  room: string
  room_code: string
  period: string
  period_number: number
  weekday: number
  start_time: string
  end_time: string
  is_active: boolean
  academic_groups: LessonGroupSummary[]
  teachers: LessonTeacherSummary[]
  created_at: string
}

export async function listRooms(params?: {
  search?: string
  page?: number
  page_size?: number
}): Promise<PaginatedResponse<RoomItem>> {
  const response = await apiClient.get<PaginatedResponse<RoomItem>>(
    '/timetable/rooms/',
    { params },
  )
  return response.data
}

export async function createRoom(payload: {
  code: string
  name: string
  building?: string
  capacity: number
  is_active?: boolean
}): Promise<RoomItem> {
  const response = await apiClient.post<RoomItem>('/timetable/rooms/', payload)
  return response.data
}

export async function updateRoom(
  roomId: string,
  payload: Partial<{
    code: string
    name: string
    building: string
    capacity: number
    is_active: boolean
  }>,
): Promise<RoomItem> {
  const response = await apiClient.patch<RoomItem>(
    `/timetable/rooms/${roomId}/`,
    payload,
  )
  return response.data
}

export async function listBellSchedules(params?: {
  page?: number
  page_size?: number
}): Promise<PaginatedResponse<BellScheduleItem>> {
  const response = await apiClient.get<PaginatedResponse<BellScheduleItem>>(
    '/timetable/bell-schedules/',
    { params },
  )
  return response.data
}

export async function createBellSchedule(payload: {
  name: string
}): Promise<BellScheduleItem> {
  const response = await apiClient.post<BellScheduleItem>(
    '/timetable/bell-schedules/',
    payload,
  )
  return response.data
}

export async function listLessonRules(params?: {
  course_offering?: string
  room?: string
  weekday?: number
  page?: number
  page_size?: number
}): Promise<PaginatedResponse<WeeklyLessonRuleItem>> {
  const response = await apiClient.get<
    PaginatedResponse<WeeklyLessonRuleItem>
  >('/timetable/lesson-rules/', { params })
  return response.data
}

export async function createLessonRule(payload: {
  course_offering: string
  room: string
  period: string
  weekday: number
  academic_group_ids?: string[]
  teacher_ids?: string[]
}): Promise<WeeklyLessonRuleItem> {
  const response = await apiClient.post<WeeklyLessonRuleItem>(
    '/timetable/lesson-rules/',
    payload,
  )
  return response.data
}

export async function updateLessonRule(
  ruleId: string,
  payload: Partial<{
    course_offering: string
    room: string
    period: string
    weekday: number
    academic_group_ids: string[]
    teacher_ids: string[]
    is_active: boolean
  }>,
): Promise<WeeklyLessonRuleItem> {
  const response = await apiClient.patch<WeeklyLessonRuleItem>(
    `/timetable/lesson-rules/${ruleId}/`,
    payload,
  )
  return response.data
}

export async function deleteLessonRule(ruleId: string): Promise<void> {
  await apiClient.delete(`/timetable/lesson-rules/${ruleId}/`)
}
