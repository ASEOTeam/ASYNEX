import { createContext } from 'react'

import type { AuthUser, WebRole } from '@/api/types'

export type AuthStatus = 'loading' | 'authenticated' | 'unauthenticated'

export interface LoginCredentials {
  loginId: string
  password: string
  remember: boolean
}

export interface AuthContextValue {
  status: AuthStatus
  user: AuthUser | null
  role: WebRole | null
  sessionMessage: string | null
  clearSessionMessage: () => void
  login: (credentials: LoginCredentials) => Promise<void>
  logout: () => Promise<void>
}

export const AuthContext = createContext<AuthContextValue | null>(null)
