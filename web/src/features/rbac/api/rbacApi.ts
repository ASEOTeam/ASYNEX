import { apiClient } from '@/api/client'
import type { PaginatedResponse } from '@/features/staffTeachers/api/staffTeachersApi'

export type RoleScope = 'any' | 'global' | 'department'

export interface PermissionItem {
  id: string
  code: string
  name: string
  description: string
  is_active: boolean
}

export interface RoleItem {
  id: string
  code: string
  name: string
  description: string
  scope: RoleScope
  is_active: boolean
  permission_codes: string[]
  created_at: string
  updated_at: string
}

export interface CreateRoleRequest {
  code: string
  name: string
  description?: string
  scope?: RoleScope
  is_active?: boolean
  permission_codes?: string[]
}

export interface UpdateRoleRequest {
  code?: string
  name?: string
  description?: string
  scope?: RoleScope
  is_active?: boolean
  permission_codes?: string[]
}

export interface RoleAssignmentItem {
  id: string
  user: string
  user_login_id: string
  role: string
  role_code: string
  role_name: string
  department: string | null
  department_code: string | null
  assigned_by: string | null
  is_active: boolean
  revoked_at: string | null
  created_at: string
  updated_at: string
}

export interface UserEffectivePermissionsResponse {
  user_id: string
  login_id: string
  department: string | null
  permissions: string[]
}

export async function listPermissions(): Promise<PermissionItem[]> {
  const response = await apiClient.get<PermissionItem[]>(
    '/access-control/permissions/',
  )
  return response.data
}

export async function listRoles(params?: {
  page?: number
  page_size?: number
}): Promise<PaginatedResponse<RoleItem>> {
  const response = await apiClient.get<PaginatedResponse<RoleItem>>(
    '/access-control/roles/',
    { params },
  )
  return response.data
}

export async function getRole(roleId: string): Promise<RoleItem> {
  const response = await apiClient.get<RoleItem>(
    `/access-control/roles/${roleId}/`,
  )
  return response.data
}

export async function createRole(payload: CreateRoleRequest): Promise<RoleItem> {
  const response = await apiClient.post<RoleItem>(
    '/access-control/roles/',
    payload,
  )
  return response.data
}

export async function updateRole(
  roleId: string,
  payload: UpdateRoleRequest,
): Promise<RoleItem> {
  const response = await apiClient.patch<RoleItem>(
    `/access-control/roles/${roleId}/`,
    payload,
  )
  return response.data
}

export async function listRoleAssignments(params?: {
  user?: string
  role?: string
  department?: string
  is_active?: 'true' | 'false'
  page?: number
  page_size?: number
}): Promise<PaginatedResponse<RoleAssignmentItem>> {
  const response = await apiClient.get<PaginatedResponse<RoleAssignmentItem>>(
    '/access-control/assignments/',
    { params },
  )
  return response.data
}

export async function assignRole(payload: {
  user: string
  role: string
  department?: string | null
}): Promise<RoleAssignmentItem> {
  const response = await apiClient.post<RoleAssignmentItem>(
    '/access-control/assignments/',
    payload,
  )
  return response.data
}

export async function revokeRoleAssignment(assignmentId: string): Promise<void> {
  await apiClient.delete(`/access-control/assignments/${assignmentId}/`)
}

export async function getUserEffectivePermissions(
  userId: string,
  department?: string,
): Promise<UserEffectivePermissionsResponse> {
  const response = await apiClient.get<UserEffectivePermissionsResponse>(
    `/access-control/users/${userId}/permissions/`,
    { params: department ? { department } : undefined },
  )
  return response.data
}
