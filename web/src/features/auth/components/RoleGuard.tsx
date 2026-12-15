import { Navigate, Outlet } from 'react-router-dom'

import type { WebRole } from '@/api/types'

import { useAuth } from '../hooks/useAuth'

export function RoleGuard({ allowedRoles }: { allowedRoles: WebRole[] }) {
  const { role } = useAuth()

  if (!role || !allowedRoles.includes(role)) {
    return <Navigate to="/unauthorized" replace />
  }

  return <Outlet />
}
