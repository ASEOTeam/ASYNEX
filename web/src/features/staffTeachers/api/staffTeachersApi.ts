import { apiClient } from '@/api/client'
import type { AuthUser } from '@/api/types'

export type PersonnelUserType = 'staff' | 'teacher'

export interface PaginatedResponse<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

export interface DepartmentItem {
  id: string
  code: string
  name: string
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface DepartmentMembershipItem {
  id: string
  user: string
  user_login_id: string
  user_type: string
  department: string
  department_code: string
  department_name: string
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface ListUsersParams {
  user_type?: PersonnelUserType
  is_active?: 'true' | 'false' | ''
  department?: string
  search?: string
  page?: number
  page_size?: number
}

export interface CreateUserRequest {
  login_id: string
  password: string
  user_type: PersonnelUserType
  first_name?: string
  last_name?: string
  email?: string | null
  is_active?: boolean
  department_ids?: string[]
}

export interface UpdateUserRequest {
  first_name?: string
  last_name?: string
  email?: string | null
  user_type?: PersonnelUserType
  is_active?: boolean
}

export async function listUsers(
  params: ListUsersParams,
): Promise<PaginatedResponse<AuthUser>> {
  const response = await apiClient.get<PaginatedResponse<AuthUser>>(
    '/accounts/users/',
    { params },
  )
  return response.data
}

export async function getUser(userId: string): Promise<AuthUser> {
  const response = await apiClient.get<AuthUser>(`/accounts/users/${userId}/`)
  return response.data
}

export async function createUser(payload: CreateUserRequest): Promise<AuthUser> {
  const response = await apiClient.post<AuthUser>('/accounts/users/', payload)
  return response.data
}

export async function updateUser(
  userId: string,
  payload: UpdateUserRequest,
): Promise<AuthUser> {
  const response = await apiClient.patch<AuthUser>(
    `/accounts/users/${userId}/`,
    payload,
  )
  return response.data
}

export async function activateUser(userId: string): Promise<AuthUser> {
  const response = await apiClient.post<AuthUser>(
    `/accounts/users/${userId}/activate/`,
  )
  return response.data
}

export async function deactivateUser(userId: string): Promise<AuthUser> {
  const response = await apiClient.post<AuthUser>(
    `/accounts/users/${userId}/deactivate/`,
  )
  return response.data
}

export async function listDepartments(params?: {
  is_active?: 'true' | 'false'
  search?: string
  page_size?: number
}): Promise<PaginatedResponse<DepartmentItem>> {
  const response = await apiClient.get<PaginatedResponse<DepartmentItem>>(
    '/organization/departments/',
    { params },
  )
  return response.data
}

export async function listMemberships(params: {
  user?: string
  department?: string
  is_active?: 'true' | 'false'
  page_size?: number
}): Promise<PaginatedResponse<DepartmentMembershipItem>> {
  const response = await apiClient.get<
    PaginatedResponse<DepartmentMembershipItem>
  >('/organization/memberships/', { params })
  return response.data
}

export async function assignMembership(payload: {
  user: string
  department: string
}): Promise<DepartmentMembershipItem> {
  const response = await apiClient.post<DepartmentMembershipItem>(
    '/organization/memberships/',
    payload,
  )
  return response.data
}

export async function removeMembership(membershipId: string): Promise<void> {
  await apiClient.delete(`/organization/memberships/${membershipId}/`)
}
