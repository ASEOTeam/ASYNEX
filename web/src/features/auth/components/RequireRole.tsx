import { Navigate, Outlet } from "react-router-dom"

import { useAuth } from "../hooks/useAuth"
import type { WebRole } from "../types/auth"

/**
 * Only the listed roles may open the nested routes; others go back to /dashboard.
 * This hides pages in the UI – the real protection is the backend permissions.
 */
export function RequireRole({ roles }: { roles: readonly WebRole[] }) {
  const { role } = useAuth()

  if (!role || !roles.includes(role)) {
    return <Navigate to="/dashboard" replace />
  }

  return <Outlet />
}