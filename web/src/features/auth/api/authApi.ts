import { apiClient } from '@/api/client'
import type {
  AuthUser,
  LoginRequest,
  LoginResponse,
  LogoutResponse,
} from '@/api/types'

export async function loginWithPassword(
  payload: LoginRequest,
): Promise<LoginResponse> {
  const { data } = await apiClient.post<LoginResponse>('/auth/login/', payload)
  return data
}

export async function fetchCurrentUser(): Promise<AuthUser> {
  const { data } = await apiClient.get<AuthUser>('/auth/me/')
  return data
}

export async function logoutSession(refresh: string): Promise<LogoutResponse> {
  const { data } = await apiClient.post<LogoutResponse>('/auth/logout/', {
    refresh,
  })
  return data
}
