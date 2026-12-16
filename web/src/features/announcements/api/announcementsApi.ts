import { apiClient } from '@/api/client'
import type { PaginatedResponse } from '@/features/staffTeachers/api/staffTeachersApi'

export type AnnouncementStatus = 'draft' | 'published' | 'archived'

export interface AnnouncementGroupTarget {
  id: string
  code: string
  name: string
}

export interface AnnouncementStudentTarget {
  id: string
  login_id: string
}

export interface ManagedAnnouncementItem {
  id: string
  department: string
  department_code: string
  department_name: string
  author: string
  author_name: string
  title: string
  content: string
  status: AnnouncementStatus
  target_all_students: boolean
  academic_groups: AnnouncementGroupTarget[]
  students: AnnouncementStudentTarget[]
  published_at: string | null
  created_at: string
  updated_at: string
}

export interface StudentAnnouncementItem {
  id: string
  department_code: string
  department_name: string
  author_name: string
  title: string
  content: string
  target_all_students: boolean
  published_at: string | null
  created_at: string
}

export interface CreateOrUpdateAnnouncementRequest {
  department: string
  title: string
  content: string
  target_all_students?: boolean
  academic_groups?: string[]
  students?: string[]
}

export async function listManagedAnnouncements(params?: {
  status?: AnnouncementStatus | ''
  department?: string
  page?: number
  page_size?: number
}): Promise<PaginatedResponse<ManagedAnnouncementItem>> {
  const response = await apiClient.get<
    PaginatedResponse<ManagedAnnouncementItem>
  >('/announcements/', { params })
  return response.data
}

export async function getManagedAnnouncement(
  id: string,
): Promise<ManagedAnnouncementItem> {
  const response = await apiClient.get<ManagedAnnouncementItem>(
    `/announcements/${id}/`,
  )
  return response.data
}

export async function createAnnouncement(
  payload: CreateOrUpdateAnnouncementRequest,
): Promise<ManagedAnnouncementItem> {
  const response = await apiClient.post<ManagedAnnouncementItem>(
    '/announcements/',
    payload,
  )
  return response.data
}

export async function updateAnnouncement(
  id: string,
  payload: Partial<CreateOrUpdateAnnouncementRequest>,
): Promise<ManagedAnnouncementItem> {
  const response = await apiClient.patch<ManagedAnnouncementItem>(
    `/announcements/${id}/`,
    payload,
  )
  return response.data
}

export async function deleteAnnouncement(id: string): Promise<void> {
  await apiClient.delete(`/announcements/${id}/`)
}

export async function publishAnnouncement(
  id: string,
): Promise<ManagedAnnouncementItem> {
  const response = await apiClient.post<ManagedAnnouncementItem>(
    `/announcements/${id}/publish/`,
  )
  return response.data
}

export async function archiveAnnouncement(
  id: string,
): Promise<ManagedAnnouncementItem> {
  const response = await apiClient.post<ManagedAnnouncementItem>(
    `/announcements/${id}/archive/`,
  )
  return response.data
}

export async function listMyAnnouncements(params?: {
  page?: number
  page_size?: number
}): Promise<PaginatedResponse<StudentAnnouncementItem>> {
  const response = await apiClient.get<
    PaginatedResponse<StudentAnnouncementItem>
  >('/me/announcements/', { params })
  return response.data
}

export async function getMyAnnouncement(
  id: string,
): Promise<StudentAnnouncementItem> {
  const response = await apiClient.get<StudentAnnouncementItem>(
    `/me/announcements/${id}/`,
  )
  return response.data
}
