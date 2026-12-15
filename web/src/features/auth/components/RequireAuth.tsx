import { Loader2 } from "lucide-react"
import { Navigate, Outlet, useLocation } from "react-router-dom"

import { useAuth } from "../hooks/useAuth"

/** Wrap every page that needs a logged-in user. */
export function RequireAuth() {
  const { status } = useAuth()
  const location = useLocation()

  if (status === "loading") {
    return (
      <div
        role="status"
        aria-busy="true"
        className="grid min-h-dvh place-items-center bg-login-form"
      >
        <Loader2
          aria-hidden
          className="size-6 animate-spin text-login-muted motion-reduce:animate-none"
        />
      </div>
    )
  }

  if (status === "unauthenticated") {
    return <Navigate to="/login" replace state={{ from: location }} />
  }

  return <Outlet />
}