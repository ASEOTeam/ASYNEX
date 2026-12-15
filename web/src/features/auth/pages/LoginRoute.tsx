import { Navigate, useLocation } from "react-router-dom"

import { ApiError } from "@/lib/api/client"

import { useAuth } from "../hooks/useAuth"
import { NotStaffError } from "../types/auth"
import { LoginPage, type LoginValues } from "./LoginPage"
import { Loader2 } from "lucide-react"

/** Connects LoginPage to the auth state. Use this in the router instead of <LoginPage />. */
export function LoginRoute() {
    const { status, login } = useAuth()
    const location = useLocation()

    const from =
        (location.state as { from?: { pathname?: string } } | null)?.from
            ?.pathname ?? "/dashboard"

    if (status === "loading") {
        return (
            <div className="grid min-h-dvh place-items-center bg-login-form">
                <Loader2 className="size-6 animate-spin text-login-muted" />
            </div>
        )
    }

    // Already logged in (or login just succeeded): go where the user was heading.
    if (status === "authenticated") return <Navigate to={from} replace />

    async function handleSubmit(values: LoginValues) {
        try {
            // The form field is still called "email", but the backend expects `login_id`.
            await login({
                loginId: values.email,
                password: values.password,
                remember: values.remember,
            })
        } catch (error) {
            if (error instanceof NotStaffError) {
                throw new Error("login.error.staffOnly", { cause: error })
            }
            if (error instanceof ApiError && error.status === 401) {
                throw new Error("login.error.invalidCredentials", { cause: error })
            }
            if (error instanceof ApiError && error.status === 429) {
                throw new Error("login.error.tooManyAttempts", { cause: error })
            }
            throw new Error("login.error.generic", { cause: error })
        }
    }

    return <LoginPage onSubmit={handleSubmit} />
}