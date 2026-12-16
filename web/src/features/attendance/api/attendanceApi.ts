import { apiClient } from '@/api/client'

export type AttendanceShortCode = 'P' | 'A' | 'E' | 'L'

export interface AttendanceSessionItem {
  id: string
  lesson_rule: string
  course_offering_code: string
  subject_code: string
  subject_name: string
  lesson_date: string
  weekday: number
  period_number: number
  room_code: string
  status: string
  opened_by: string
  created_at: string
  updated_at: string
}

export interface AttendanceRosterStudent {
  student_id: string
  login_id: string
  full_name: string
  first_name: string
  last_name: string
  record_id: string | null
  status: string | null
  status_code: AttendanceShortCode | null
  note: string
  is_marked: boolean
  updated_at: string | null
}

export interface AttendanceRosterResponse {
  session: AttendanceSessionItem
  count: number
  roster: AttendanceRosterStudent[]
}

export interface BatchAttendanceRecordPayload {
  records: {
    student: string
    status: AttendanceShortCode
    note?: string
  }[]
}

export interface BatchAttendanceResponse {
  session_id: string
  lesson_date: string
  updated_count: number
}

export async function openAttendanceSession(payload: {
  lesson_rule: string
  lesson_date: string
}): Promise<AttendanceSessionItem> {
  const response = await apiClient.post<AttendanceSessionItem>(
    '/attendance/sessions/',
    payload,
  )
  return response.data
}

export async function getAttendanceSessionRoster(
  sessionId: string,
): Promise<AttendanceRosterResponse> {
  const response = await apiClient.get<AttendanceRosterResponse>(
    `/attendance/sessions/${sessionId}/roster/`,
  )
  return response.data
}

export async function submitAttendanceRecords(
  sessionId: string,
  payload: BatchAttendanceRecordPayload,
): Promise<BatchAttendanceResponse> {
  const response = await apiClient.put<BatchAttendanceResponse>(
    `/attendance/sessions/${sessionId}/records/`,
    payload,
  )
  return response.data
}
