import type { ReactNode } from "react"
import {
  Building2,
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
} as const

type NavEntry = {
  key: keyof typeof activeIconPaths
  to: string
  icon: LucideIcon
  end?: boolean
}

// Tabs from the ASYNEX Figma design (V02 – Boshqaruv paneli), in Figma order.
const primaryItems: NavEntry[] = [
  { key: "profile", to: "/dashboard/profile", icon: User },
  { key: "home", to: "/dashboard", icon: LayoutDashboard, end: true },
  { key: "users", to: "/dashboard/users", icon: Users },
  { key: "departments", to: "/dashboard/departments", icon: Building2 },
  { key: "rolesPermissions", to: "/dashboard/roles", icon: ShieldCheck },
  { key: "announcements", to: "/dashboard/announcements", icon: Megaphone },
  { key: "reports", to: "/dashboard/reports", icon: ChartColumn },
]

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
  /** Plug in real session cleanup here. Default: go to /login. */
  onLogout?: () => void
}

export function DashboardSidebar({ onLogout }: DashboardSidebarProps) {
  const { t } = useTranslation("common")
  const navigate = useNavigate()

  const handleLogout = onLogout ?? (() => navigate("/login", { replace: true }))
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
              onClick={handleLogout}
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
