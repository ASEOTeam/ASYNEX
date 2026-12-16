import { apiClient } from '@/api/client'
import {
  assignMembership,
  listDepartments,
  listMemberships,
  removeMembership,
  type DepartmentItem,
  type DepartmentMembershipItem,
} from '@/features/staffTeachers/api/staffTeachersApi'

export {
  assignMembership,
  listDepartments,
  listMemberships,
  removeMembership,
  type DepartmentItem,
  type DepartmentMembershipItem,
}

export interface CreateDepartmentRequest {
  code: string
  name: string
  is_active?: boolean
}

export interface UpdateDepartmentRequest {
  code?: string
  name?: string
  is_active?: boolean
}

export async function getDepartment(departmentId: string): Promise<DepartmentItem> {
  const response = await apiClient.get<DepartmentItem>(
    `/organization/departments/${departmentId}/`,
  )
  return response.data
}

export async function createDepartment(
  payload: CreateDepartmentRequest,
): Promise<DepartmentItem> {
  const response = await apiClient.post<DepartmentItem>(
    '/organization/departments/',
    payload,
  )
  return response.data
}

export async function updateDepartment(
  departmentId: string,
  payload: UpdateDepartmentRequest,
): Promise<DepartmentItem> {
  const response = await apiClient.patch<DepartmentItem>(
    `/organization/departments/${departmentId}/`,
    payload,
  )
  return response.data
}

export async function updateMembership(
  membershipId: string,
  payload: { is_active: boolean },
): Promise<DepartmentMembershipItem> {
  const response = await apiClient.patch<DepartmentMembershipItem>(
    `/organization/memberships/${membershipId}/`,
    payload,
  )
  return response.data
}
