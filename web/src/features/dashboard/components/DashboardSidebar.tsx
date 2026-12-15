import type { ReactNode } from "react"
import {
  BookOpen,
  Building2,
  CalendarDays,
  ChartNoAxesColumn,
  ClipboardCheck,
  GraduationCap,
  KeyRound,
  ListChecks,
  ChartColumn,
  LayoutDashboard,
  LogOut,
  Megaphone,
  Settings,
  ShieldCheck,
  User,
  Users,
  type LucideIcon,
} from "lucide-react"
import { useTranslation } from "react-i18next"
import { NavLink, useNavigate } from "react-router-dom"

import { cn } from "@/lib/utils"
import { useAuth } from "@/features/auth/hooks/useAuth"
import type { WebRole } from "@/features/auth/types/auth"

// Filled silhouettes share the outline icons’ 24 × 24 view box.
const activeIconPaths = {
  profile:
    "M12 2.5a4.5 4.5 0 1 0 0 9 4.5 4.5 0 0 0 0-9ZM3.5 21v-1a7 7 0 0 1 7-7h3a7 7 0 0 1 7 7v1Z",
  home:
    "M3 3h8v11H3z M13 3h8v7h-8z M3 16h8v5H3z M13 12h8v9h-8z",
  users:
    "M9 3a4 4 0 1 0 0 8 4 4 0 0 0 0-8ZM1.5 21v-2a6 6 0 0 1 6-6h3a6 6 0 0 1 6 6v2ZM15 3.4a4 4 0 1 1 0 7.2 6 6 0 0 0 0-7.2ZM16 13h.5a6 6 0 0 1 6 6v2h-4v-2a8 8 0 0 0-2.5-6Z",
  departments:
    "M3 21V3h12v18Zm3-15v2h2V6Zm4 0v2h2V6ZM6 11v2h2v-2Zm4 0v2h2v-2ZM8 16v5h2v-5ZM17 8h4v13h-4Z",
  rolesPermissions:
    "M12 2 21 6v6c0 5.2-4.4 8.6-9 10-4.6-1.4-9-4.8-9-10V6Zm-5 10 4 4 6.5-7-1.6-1.5-5 5.4-2.3-2.4Z",
  announcements:
    "M3 9h4v7H3a1 1 0 0 1-1-1v-5a1 1 0 0 1 1-1ZM9 9l12-6v18L9 16ZM4 17.5h3l1.3 4h-3Z",
  reports:
    "M3 20h18v2H3z M4 10h4v8H4z M10 3h4v15h-4z M16 7h4v11h-4z",
  settings:
    "M10 2h4l.7 2.6 1.8 1 2.6-.7 2 3.4-1.9 1.9v3.6l1.9 1.9-2 3.4-2.6-.7-1.8 1L14 22h-4l-.7-2.6-1.8-1-2.6.7-2-3.4 1.9-1.9v-3.6L2.9 8.3l2-3.4 2.6.7 1.8-1ZM12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8Z",
  students:
    "M1 8 12 2l11 6-11 6L1 8Zm4 4 7 4 7-4v6c-4 4-10 4-14 0v-6Zm16-2h2v9h-2Z",
  activationCodes:
    "M8 2a6 6 0 1 0 3.5 10.9L15 16v3h3v3h4v-5L13.8 9A6 6 0 0 0 8 2Zm0 3a2 2 0 1 0 0 4 2 2 0 0 0 0-4Z",
  schedule:
    "M3 4h3V2h2v2h8V2h2v2h3v18H3Zm2 6v10h14V10Zm2 2h3v2H7Zm5 0h3v2h-3Zm-5 4h3v2H7Zm5 0h3v2h-3Z",
  attendanceGrades:
    "M8 2h8v3h5v17H3V5h5Zm2 2v3h4V4Zm-3 9 4 4 7-7-1.5-1.5-5.5 5.5-2.5-2.5Z",
  groupsSubjects:
    "M2 3c4-1 7 0 9 2v17c-3-2-6-3-9-2Zm11 2c2-2 5-3 9-2v17c-3-1-6 0-9 2Z",
  attendance:
    "M2 5 5 8 10 3 8.5 1.5 5 5 3.5 3.5ZM12 3h10v4H12ZM2 13l3 3 5-5-1.5-1.5L5 13l-1.5-1.5ZM12 11h10v4H12ZM2 19l3 3 5-5-1.5-1.5L5 19l-1.5-1.5ZM12 19h10v3H12Z",
  grades:
    "M3 12h4v10H3ZM10 3h4v19h-4ZM17 7h4v15h-4Z",
} as const

type NavEntry = {
  key: keyof typeof activeIconPaths
  to: string
  icon: LucideIcon
  end?: boolean
}

// Tabs from the ASYNEX Figma design (V02 – Boshqaruv paneli), in Figma order.
const adminItems: NavEntry[] = [
  { key: "profile", to: "/dashboard/profile", icon: User },
  { key: "home", to: "/dashboard", icon: LayoutDashboard, end: true },
  { key: "users", to: "/dashboard/users", icon: Users },
  { key: "departments", to: "/dashboard/departments", icon: Building2 },
  { key: "rolesPermissions", to: "/dashboard/roles", icon: ShieldCheck },
  { key: "announcements", to: "/dashboard/announcements", icon: Megaphone },
  { key: "reports", to: "/dashboard/reports", icon: ChartColumn },
]

const staffItems: NavEntry[] = [
  { key: "profile", to: "/dashboard/profile", icon: User },
  { key: "home", to: "/dashboard", icon: LayoutDashboard, end: true },
  { key: "students", to: "/dashboard/students", icon: GraduationCap },
  { key: "activationCodes", to: "/dashboard/activation-codes", icon: KeyRound },
  { key: "schedule", to: "/dashboard/schedule", icon: CalendarDays },
  { key: "attendanceGrades", to: "/dashboard/attendance-grades", icon: ClipboardCheck },
  { key: "announcements", to: "/dashboard/announcements", icon: Megaphone },
  { key: "reports", to: "/dashboard/reports", icon: ChartColumn },
]

const teacherItems: NavEntry[] = [
  { key: "profile", to: "/dashboard/profile", icon: User },
  { key: "home", to: "/dashboard", icon: LayoutDashboard, end: true },
  { key: "schedule", to: "/dashboard/schedule", icon: CalendarDays },
  { key: "groupsSubjects", to: "/dashboard/groups-subjects", icon: BookOpen },
  { key: "attendance", to: "/dashboard/attendance", icon: ListChecks },
  { key: "grades", to: "/dashboard/grades", icon: ChartNoAxesColumn },
]

const sidebarConfig: Record<WebRole, NavEntry[]> = {
  admin: adminItems,
  staff: staffItems,
  teacher: teacherItems,
}

const settingsItem: NavEntry = {
  key: "settings",
  to: "/dashboard/settings",
  icon: Settings,
}

const itemBase = cn(
  "group relative flex h-10 w-full items-center justify-center gap-2 rounded-[8px] border border-transparent text-sm font-medium transition-all duration-200",
  "lg:justify-start lg:px-3",
  "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-neutral-500",
)

const itemIdle =
  "rounded-[8px] text-neutral-600 hover:rounded-[8px] hover:bg-neutral-200/60 hover:text-neutral-950 dark:text-neutral-400 dark:hover:rounded-[8px] dark:hover:bg-neutral-800 dark:hover:text-neutral-100"

const itemActive =
  "rounded-[8px] border border-neutral-200/80 bg-white font-bold text-neutral-950 shadow-sm " +
  "dark:border-neutral-700 dark:bg-neutral-800 dark:text-white dark:shadow-white/10"

/** Icon-rail tooltip (visible below lg, where labels are hidden). */
function RailTooltip({ children }: { children: ReactNode }) {
  return (
    <span
      aria-hidden
      className={cn(
        "pointer-events-none absolute left-full top-1/2 z-50 ml-3 -translate-y-1/2 whitespace-nowrap",
        "rounded-[8px] border border-neutral-200 bg-white px-3 py-1.5 text-xs text-neutral-800 shadow-sm dark:border-neutral-700 dark:bg-neutral-800 dark:text-white",
        "opacity-0 transition-opacity group-hover:opacity-100 group-focus-visible:opacity-100 lg:hidden",
      )}
    >
      {children}
    </span>
  )
}

function SidebarNavLink({ item, label }: { item: NavEntry; label: string }) {
  const Icon = item.icon

  return (
    <NavLink
      to={item.to}
      end={item.end}
      aria-label={label}
      className={({ isActive }) =>
        cn(itemBase, isActive ? itemActive : itemIdle)
      }
    >
      {({ isActive }) => (
        <>
          {isActive ? (
            <svg aria-hidden viewBox="0 0 24 24" fill="currentColor" className="size-[18px] shrink-0">
              <path d={activeIconPaths[item.key]} fillRule="evenodd" />
            </svg>
          ) : (
            <Icon aria-hidden className="size-[18px] shrink-0 stroke-[1.65]" />
          )}
          <span className="hidden truncate lg:inline">{label}</span>
          <RailTooltip>{label}</RailTooltip>
        </>
      )}
    </NavLink>
  )
}

interface DashboardSidebarProps {
  /** Override the default logout (clear the session, go to /login). */
  onLogout?: () => void | Promise<void>
}

export function DashboardSidebar({ onLogout }: DashboardSidebarProps) {
  const { t } = useTranslation("common")
  const navigate = useNavigate()
  const { role, logout } = useAuth()

  // Pages are wrapped in <RequireAuth>, so a role is always present here.
  if (!role) return null

  const handleLogout =
    onLogout ??
    (async () => {
      await logout()
      navigate("/login", { replace: true })
    })
  const primaryItems = sidebarConfig[role]
  const logoutLabel = t("dashboard.nav.logout")

  return (
    <aside className="flex w-16 shrink-0 flex-col px-2 py-4 lg:w-[262px] lg:px-3">
      <div className="flex h-10 items-center justify-center font-bbh text-xl font-bold leading-none tracking-tight lg:justify-start lg:px-3">
        <span className="sr-only">ASYNEX</span>
        <span aria-hidden className="lg:hidden">
          A
        </span>
        <span aria-hidden className="hidden lg:inline">
          ASYNEX
        </span>
      </div>

      <div className="hidden truncate px-3 text-[10px] font-medium uppercase tracking-wide text-neutral-500 dark:text-neutral-400 lg:block">
        {t(`dashboard.nav.roleNames.${role}`)}
      </div>

      <nav
        aria-label={t("dashboard.nav.label")}
        className="mt-4 flex min-h-0 flex-1 flex-col"
      >
        <ul className="flex flex-col gap-1 lg:overflow-y-auto">
          {primaryItems.map((item) => (
            <li key={item.key}>
              <SidebarNavLink
                item={item}
                label={t(`dashboard.nav.${item.key}`)}
              />
            </li>
          ))}
        </ul>

        <ul className="mt-auto flex flex-col gap-1 border-t border-neutral-200 pt-3 dark:border-neutral-800">
          <li>
            <SidebarNavLink
              item={settingsItem}
              label={t(`dashboard.nav.${settingsItem.key}`)}
            />
          </li>
          <li>
            <button
              type="button"
              onClick={() => void handleLogout()}
              aria-label={logoutLabel}
              className={cn(itemBase, itemIdle)}
            >
              <LogOut aria-hidden className="size-[18px] shrink-0 stroke-[1.65]" />
              <span className="hidden truncate lg:inline">{logoutLabel}</span>
              <RailTooltip>{logoutLabel}</RailTooltip>
            </button>
          </li>
        </ul>
      </nav>
    </aside>
  )
}
