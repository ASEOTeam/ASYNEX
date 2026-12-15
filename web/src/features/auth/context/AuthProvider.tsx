import {
    useCallback,
    useEffect,
    useMemo,
    useState,
    type ReactNode,
} from "react"

import {
    clearTokens,
    getRefreshToken,
    onAuthLost,
    setAccessToken,
    setRefreshToken,
} from "@/lib/api/tokenStorage"

import { fetchCurrentUser, loginRequest, logoutRequest } from "../api/auth-api"
import {
    AuthContext,
    type AuthContextValue,
    type AuthStatus,
    type LoginCredentials,
} from "./auth-context"
import { resolveWebRole } from "../lib/resolve-web-role"
import { NotStaffError, type AuthUser } from "../types/auth"

let restorePromise: Promise<AuthUser | null> | null = null

function restoreSession(): Promise<AuthUser | null> {
    if (!getRefreshToken()) {
        return Promise.resolve(null)
    }

    if (!restorePromise) {
        restorePromise = fetchCurrentUser()
            .then((me) => {
                if (resolveWebRole(me) === null) {
                    clearTokens()
                    return null
                }

                return me
            })
            .catch(() => {
                return null
            })
            .finally(() => {
                restorePromise = null
            })
    }

    return restorePromise
}

export function AuthProvider({ children }: { children: ReactNode }) {
    const [status, setStatus] = useState<AuthStatus>("loading")
    const [user, setUser] = useState<AuthUser | null>(null)

    // On app start / page reload: if a refresh token exists, restore the session.
    useEffect(() => {
        let cancelled = false

        async function restore() {
            const me = await restoreSession()

            if (cancelled) return

            if (!me) {
                setUser(null)
                setStatus("unauthenticated")
                return
            }

            setUser(me)
            setStatus("authenticated")
        }

        void restore()

        return () => {
            cancelled = true
        }
    }, [])

    // The session expired or was revoked while the app was open.
    useEffect(
        () =>
            onAuthLost(() => {
                setUser(null)
                setStatus("unauthenticated")
            }),
        [],
    )

    const login = useCallback(
        async ({ loginId, password, remember }: LoginCredentials) => {
            clearTokens()
            const data = await loginRequest(loginId, password)

            // Students use the mobile app: do not keep their session on the web.
            if (resolveWebRole(data.user) === null) throw new NotStaffError()

            setAccessToken(data.access)
            setRefreshToken(data.refresh, remember)
            setUser(data.user)
            setStatus("authenticated")
        },
        [],
    )

    const logout = useCallback(async () => {
        const refresh = getRefreshToken()

        try {
            if (refresh) await logoutRequest(refresh)
        } catch {
            // Ignore: the local session is cleared either way.
        }

        clearTokens()
        setUser(null)
        setStatus("unauthenticated")
    }, [])

    const value = useMemo<AuthContextValue>(
        () => ({
            status,
            user,
            role: user ? resolveWebRole(user) : null,
            login,
            logout,
        }),
        [status, user, login, logout],
    )

    return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}