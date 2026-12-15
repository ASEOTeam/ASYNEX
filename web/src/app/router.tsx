import { createBrowserRouter, Navigate } from "react-router-dom"

import { RequireAuth } from "@/features/auth/components/RequireAuth"
import { RequireRole } from "@/features/auth/components/RequireRole"
import { LoginRoute } from "@/features/auth/pages/LoginRoute"
import { DashboardPage } from "@/features/dashboard/pages/DashboardPage"
import { DepartmentsPage } from "@/features/dashboard/pages/DepartmentsPage"
import { StudentsPage } from "@/features/dashboard/pages/StudentsPage"
import { UsersPage } from "@/features/dashboard/pages/UsersPage"

export const router = createBrowserRouter([
  { path: "/", element: <Navigate to="/login" replace /> },
  { path: "/login", element: <LoginRoute /> },
  {
    element: <RequireAuth />,
    children: [
      { path: "/dashboard", element: <DashboardPage /> },
      {
        element: <RequireRole roles={["admin"]} />,
        children: [
          { path: "/dashboard/users", element: <UsersPage /> },
          { path: "/dashboard/departments", element: <DepartmentsPage /> },
        ],
      },
      {
        element: <RequireRole roles={["staff"]} />,
        children: [{ path: "/dashboard/students", element: <StudentsPage /> }],
      },
    ],
  },
  { path: "*", element: <Navigate to="/login" replace /> },
])