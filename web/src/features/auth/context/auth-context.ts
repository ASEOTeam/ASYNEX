import { createContext } from "react"

import type { AuthUser, WebRole } from "../types/auth"

export type AuthStatus = "loading" | "authenticated" | "unauthenticated"

export interface LoginCredentials {
  loginId: string
  password: string
  remember: boolean
}

export interface AuthContextValue {
  status: AuthStatus
  user: AuthUser | null
  role: WebRole | null
  login: (credentials: LoginCredentials) => Promise<void>
  logout: () => Promise<void>
}

export const AuthContext = createContext<AuthContextValue | null>(null)