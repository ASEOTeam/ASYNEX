export type UserType = 'student' | 'teacher' | 'staff'

export type WebRole = 'admin' | 'staff' | 'teacher'

export interface DepartmentMembership {
  department_id: string
  department_code: string
  department_name: string
}

/** Matches `backend/apps/accounts/serializers.py` -> `AuthenticatedUserSerializer`. */
export interface AuthUser {
  id: string
  login_id: string
  email: string | null
  first_name: string
  last_name: string
  user_type: UserType
  web_role: WebRole | null
  memberships: DepartmentMembership[]
  is_active: boolean
  is_staff: boolean
  last_login: string | null
  created_at: string
}

export interface LoginRequest {
  login_id: string
  password: string
}

export interface LoginResponse {
  access: string
  refresh: string
  user: AuthUser
}

export interface RefreshResponse {
  access: string
  refresh: string
}

export interface LogoutResponse {
  status: string
  message: string
}

export interface HealthResponse {
  status: string
  service: string
  version: string
}
