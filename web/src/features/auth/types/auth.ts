export type UserType = "student" | "staff" | "teacher"

/** Which dashboard the user sees. */
export type WebRole = "admin" | "staff" | "teacher"

export interface Membership {
  department_id: string
  department_code: string
  department_name: string
}

/** Shape of `user` in POST /auth/login/ and of GET /auth/me/. */
export interface AuthUser {
  id: string
  login_id: string
  email: string
  first_name: string
  last_name: string
  user_type: UserType
  is_active: boolean
  is_staff: boolean
  last_login: string | null
  created_at: string
  /** Computed by the backend. null = no web access (students). */
  web_role: WebRole | null
  memberships: Membership[]
}

export interface LoginResponse {
  access: string
  refresh: string
  user: AuthUser
}

/** Thrown when an account that must not use the web app (a student) logs in. */
export class NotStaffError extends Error {
  constructor() {
    super("This account cannot use the web app.")
    this.name = "NotStaffError"
  }
}