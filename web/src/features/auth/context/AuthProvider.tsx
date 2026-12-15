import {
  useCallback,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react'

import {
  clearTokens,
  getRefreshToken,
  setAccessToken,
  setRefreshToken,
  subscribeSessionLost,
} from '@/api/tokenStorage'
import type { AuthUser } from '@/api/types'
import i18n from '@/i18n'

import { fetchCurrentUser, loginWithPassword, logoutSession } from '../api/authApi'
import {
  AuthContext,
  type AuthContextValue,
  type AuthStatus,
  type LoginCredentials,
} from './authContext'

export class StudentPortalAccessError extends Error {
  constructor() {
    super(i18n.t('auth.studentBlocked'))
    this.name = 'StudentPortalAccessError'
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [status, setStatus] = useState<AuthStatus>('loading')
  const [user, setUser] = useState<AuthUser | null>(null)
  const [sessionMessage, setSessionMessage] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false

    async function restoreSession() {
      if (!getRefreshToken()) {
        if (!cancelled) {
          setUser(null)
          setStatus('unauthenticated')
        }
        return
      }

      try {
        const me = await fetchCurrentUser()
        if (cancelled) return

        if (me.web_role === null || me.user_type === 'student') {
          clearTokens()
          setUser(null)
          setStatus('unauthenticated')
          return
        }

        setUser(me)
        setStatus('authenticated')
      } catch {
        if (!cancelled) {
          clearTokens()
          setUser(null)
          setStatus('unauthenticated')
        }
      }
    }

    void restoreSession()
    return () => {
      cancelled = true
    }
  }, [])

  useEffect(() => {
    return subscribeSessionLost(() => {
      setUser(null)
      setStatus('unauthenticated')
      setSessionMessage(i18n.t('auth.sessionExpired'))
    })
  }, [])

  const clearSessionMessage = useCallback(() => {
    setSessionMessage(null)
  }, [])

  const login = useCallback(
    async ({ loginId, password, remember }: LoginCredentials) => {
      clearTokens()
      setSessionMessage(null)

      const data = await loginWithPassword({
        login_id: loginId.trim(),
        password,
      })

      if (data.user.web_role === null || data.user.user_type === 'student') {
        throw new StudentPortalAccessError()
      }

      setAccessToken(data.access)
      setRefreshToken(data.refresh, remember)
      setUser(data.user)
      setStatus('authenticated')
    },
    [],
  )

  const logout = useCallback(async () => {
    const refresh = getRefreshToken()
    try {
      if (refresh) {
        await logoutSession(refresh)
      }
    } catch {
      // Clear local session even if token was already expired/blacklisted.
    } finally {
      clearTokens()
      setUser(null)
      setStatus('unauthenticated')
    }
  }, [])

  const value = useMemo<AuthContextValue>(
    () => ({
      status,
      user,
      role: user?.web_role ?? null,
      sessionMessage,
      clearSessionMessage,
      login,
      logout,
    }),
    [status, user, sessionMessage, clearSessionMessage, login, logout],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
