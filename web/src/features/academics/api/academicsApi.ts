import { apiClient } from '@/api/client'
import type { PaginatedResponse } from '@/features/staffTeachers/api/staffTeachersApi'

export interface AcademicTermItem {
  id: string
  name: string
  start_date: string
  end_date: string
  is_active: boolean
  created_at: string
}

export interface AcademicGroupItem {
  id: string
  code: string
  name: string
  academic_term: string
  academic_term_name: string
  is_active: boolean
  created_at: string
}

export interface SubjectItem {
  id: string
  code: string
  name: string
  credits: number
  is_active: boolean
  created_at: string
}

export interface CourseOfferingGroupSummary {
  id: string
  code: string
  name: string
}

export interface CourseOfferingItem {
  id: string
  code: string
  subject: string
  subject_code: string
  subject_name: string
  academic_term: string
  academic_term_name: string
  academic_groups: CourseOfferingGroupSummary[]
  is_active: boolean
  created_at: string
}

export interface TeachingAssignmentItem {
  id: string
  course_offering: string
  course_offering_code: string
  teacher: string
  teacher_login_id: string
  teacher_name: string
  is_active: boolean
  created_at: string
}

export async function listAcademicTerms(params?: {
  page?: number
  page_size?: number
}): Promise<PaginatedResponse<AcademicTermItem>> {
  const response = await apiClient.get<PaginatedResponse<AcademicTermItem>>(
    '/academics/terms/',
    { params },
  )
  return response.data
}

export async function createAcademicTerm(payload: {
  name: string
  start_date: string
  end_date: string
  is_active?: boolean
}): Promise<AcademicTermItem> {
  const response = await apiClient.post<AcademicTermItem>(
    '/academics/terms/',
    payload,
  )
  return response.data
}

export async function updateAcademicTerm(
  termId: string,
  payload: Partial<{
    name: string
    start_date: string
    end_date: string
    is_active: boolean
  }>,
): Promise<AcademicTermItem> {
  const response = await apiClient.patch<AcademicTermItem>(
    `/academics/terms/${termId}/`,
    payload,
  )
  return response.data
}

export async function listAcademicGroups(params?: {
  academic_term?: string
  search?: string
  page?: number
  page_size?: number
}): Promise<PaginatedResponse<AcademicGroupItem>> {
  const response = await apiClient.get<PaginatedResponse<AcademicGroupItem>>(
    '/academics/groups/',
    { params },
  )
  return response.data
}

export async function createAcademicGroup(payload: {
  code: string
  name: string
  academic_term: string
  is_active?: boolean
}): Promise<AcademicGroupItem> {
  const response = await apiClient.post<AcademicGroupItem>(
    '/academics/groups/',
    payload,
  )
  return response.data
}

export async function updateAcademicGroup(
  groupId: string,
  payload: Partial<{
    code: string
    name: string
    academic_term: string
    is_active: boolean
  }>,
): Promise<AcademicGroupItem> {
  const response = await apiClient.patch<AcademicGroupItem>(
    `/academics/groups/${groupId}/`,
    payload,
  )
  return response.data
}

export async function listSubjects(params?: {
  search?: string
  page?: number
  page_size?: number
}): Promise<PaginatedResponse<SubjectItem>> {
  const response = await apiClient.get<PaginatedResponse<SubjectItem>>(
    '/academics/subjects/',
    { params },
  )
  return response.data
}

export async function createSubject(payload: {
  code: string
  name: string
  credits: number
  is_active?: boolean
}): Promise<SubjectItem> {
  const response = await apiClient.post<SubjectItem>(
    '/academics/subjects/',
    payload,
  )
  return response.data
}

export async function updateSubject(
  subjectId: string,
  payload: Partial<{
    code: string
    name: string
    credits: number
    is_active: boolean
  }>,
): Promise<SubjectItem> {
  const response = await apiClient.patch<SubjectItem>(
    `/academics/subjects/${subjectId}/`,
    payload,
  )
  return response.data
}

export async function listCourseOfferings(params?: {
  academic_term?: string
  subject?: string
  search?: string
  page?: number
  page_size?: number
}): Promise<PaginatedResponse<CourseOfferingItem>> {
  const response = await apiClient.get<PaginatedResponse<CourseOfferingItem>>(
    '/academics/course-offerings/',
    { params },
  )
  return response.data
}

export async function createCourseOffering(payload: {
  code: string
  subject: string
  academic_term: string
  academic_group_ids?: string[]
  is_active?: boolean
}): Promise<CourseOfferingItem> {
  const response = await apiClient.post<CourseOfferingItem>(
    '/academics/course-offerings/',
    payload,
  )
  return response.data
}

export async function updateCourseOffering(
  offeringId: string,
  payload: Partial<{
    code: string
    subject: string
    academic_term: string
    academic_group_ids: string[]
    is_active: boolean
  }>,
): Promise<CourseOfferingItem> {
  const response = await apiClient.patch<CourseOfferingItem>(
    `/academics/course-offerings/${offeringId}/`,
    payload,
  )
  return response.data
}

export async function listTeachingAssignments(params?: {
  course_offering?: string
  teacher?: string
  page?: number
  page_size?: number
}): Promise<PaginatedResponse<TeachingAssignmentItem>> {
  const response = await apiClient.get<
    PaginatedResponse<TeachingAssignmentItem>
  >('/academics/teaching-assignments/', { params })
  return response.data
}

export async function createTeachingAssignment(payload: {
  course_offering: string
  teacher: string
}): Promise<TeachingAssignmentItem> {
  const response = await apiClient.post<TeachingAssignmentItem>(
    '/academics/teaching-assignments/',
    payload,
  )
  return response.data
}

export async function removeTeachingAssignment(
  assignmentId: string,
): Promise<void> {
  await apiClient.delete(`/academics/teaching-assignments/${assignmentId}/`)
}
