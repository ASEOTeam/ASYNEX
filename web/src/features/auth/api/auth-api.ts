import { apiFetch } from "@/lib/api/client"

import type { AuthUser, LoginResponse } from "../types/auth"

export function loginRequest(loginId: string, password: string) {
  return apiFetch<LoginResponse>("/auth/login/", {
    method: "POST",
    auth: false,
    body: { login_id: loginId, password },
  })
}

export function logoutRequest(refresh: string) {
  return apiFetch<{ status: string; message: string }>("/auth/logout/", {
    method: "POST",
    body: { refresh },
  })
}

export function fetchCurrentUser() {
  return apiFetch<AuthUser>("/auth/me/")
}