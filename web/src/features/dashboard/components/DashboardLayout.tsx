import {
  Bell,
  BookOpen,
  Building2,
  CalendarDays,
  ClipboardCheck,
  GraduationCap,
  KeyRound,
  LayoutDashboard,
  ListChecks,
  LogOut,
  Megaphone,
  Menu,
  Moon,
  Settings,
  ShieldCheck,
  Sun,
  UserCog,
  X,
  type LucideIcon,
} from 'lucide-react'
import { useState, type ReactNode } from 'react'
import { useTranslation } from 'react-i18next'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'

import type { WebRole } from '@/api/types'
import { BrandMark } from '@/components/BrandMark'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { useAuth } from '@/features/auth/hooks/useAuth'
import { SUPPORTED_LANGUAGES } from '@/i18n'
import { useTheme } from '@/lib/themeContext'
import { cn } from '@/lib/utils'

interface NavItem {
  labelKey: string
  to: string
  icon: LucideIcon
  end?: boolean
}

const ROLE_NAV_ITEMS: Record<WebRole, NavItem[]> = {
  admin: [
    { labelKey: 'nav.overview', to: '/dashboard', icon: LayoutDashboard, end: true },
    { labelKey: 'nav.staff', to: '/dashboard/staff', icon: UserCog },
    { labelKey: 'nav.teachers', to: '/dashboard/teachers', icon: GraduationCap },
    { labelKey: 'nav.departments', to: '/dashboard/departments', icon: Building2 },
    { labelKey: 'nav.academics', to: '/dashboard/academics', icon: BookOpen },
    { labelKey: 'nav.timetable', to: '/dashboard/timetable', icon: CalendarDays },
    { labelKey: 'nav.roles', to: '/dashboard/roles', icon: ShieldCheck },
    { labelKey: 'nav.students', to: '/dashboard/students', icon: GraduationCap },
    { labelKey: 'nav.activationCodes', to: '/dashboard/activation-codes', icon: KeyRound },
    { labelKey: 'nav.announcements', to: '/dashboard/announcements', icon: Megaphone },
  ],
  staff: [
    { labelKey: 'nav.overview', to: '/dashboard', icon: LayoutDashboard, end: true },
    { labelKey: 'nav.students', to: '/dashboard/students', icon: GraduationCap },
    { labelKey: 'nav.activationCodes', to: '/dashboard/activation-codes', icon: KeyRound },
    { labelKey: 'nav.announcements', to: '/dashboard/announcements', icon: Megaphone },
  ],
  teacher: [
    { labelKey: 'nav.overview', to: '/dashboard', icon: LayoutDashboard, end: true },
    { labelKey: 'nav.teacherWorkspace', to: '/dashboard/teacher', icon: BookOpen },
    { labelKey: 'nav.attendance', to: '/dashboard/attendance', icon: ListChecks },
    { labelKey: 'nav.grades', to: '/dashboard/grades', icon: ClipboardCheck },
  ],
}

export function DashboardLayout({ children }: { children?: ReactNode }) {
  const { t, i18n } = useTranslation()
  const { theme, toggleTheme } = useTheme()
  const { user, role, logout } = useAuth()
  const navigate = useNavigate()
  const [mobileOpen, setMobileOpen] = useState(false)

  if (!user || !role) return null

  const items = ROLE_NAV_ITEMS[role]
  const displayName =
    `${user.first_name} ${user.last_name}`.trim() || user.login_id

  async function handleLogout() {
    await logout()
    navigate('/login', { replace: true })
  }

  const initials =
    displayName
      .split(/\s+/)
      .filter(Boolean)
      .slice(0, 2)
      .map((p) => p[0]?.toUpperCase())
      .join('') || '?'

  const navLinkClass = ({ isActive }: { isActive: boolean }) =>
    cn(
      'group relative flex items-center gap-3 rounded-xl px-3 py-2 text-sm font-medium transition-colors',
      isActive
        ? 'bg-[var(--primary-soft)] text-[var(--primary)] before:absolute before:inset-y-2 before:-left-3 before:w-1 before:rounded-r-full before:bg-[var(--primary)]'
        : 'text-[var(--muted-foreground)] hover:bg-[var(--muted)] hover:text-[var(--foreground)]',
    )

  return (
    <div className="flex min-h-screen bg-[var(--background)] text-[var(--foreground)]">
      {mobileOpen && (
        <div
          className="animate-fade-in fixed inset-0 z-30 bg-slate-950/40 backdrop-blur-sm lg:hidden"
          onClick={() => setMobileOpen(false)}
        />
      )}

      <aside
        className={cn(
          'fixed inset-y-0 left-0 z-40 flex w-64 flex-col border-r border-[var(--border)] bg-[var(--card)] transition-transform duration-200 lg:sticky lg:top-0 lg:h-screen lg:translate-x-0',
          mobileOpen ? 'translate-x-0 shadow-pop' : '-translate-x-full',
        )}
      >
        <div className="flex h-16 shrink-0 items-center justify-between px-5">
          <BrandMark name={t('app.name')} />
          <button
            type="button"
            aria-label="Close sidebar"
            className="cursor-pointer rounded-lg p-1.5 text-[var(--muted-foreground)] hover:bg-[var(--muted)] lg:hidden"
            onClick={() => setMobileOpen(false)}
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="mx-3 mb-2 rounded-xl border border-[var(--border)] bg-[var(--muted)]/50 px-3 py-2.5">
          <Badge>{t(`roles.${role}`)}</Badge>
          {user.memberships.length > 0 && (
            <p className="mt-1.5 truncate text-xs text-[var(--muted-foreground)]">
              {user.memberships.map((m) => m.department_code).join(', ')}
            </p>
          )}
        </div>

        <nav
          className="flex flex-1 flex-col gap-0.5 overflow-y-auto px-3 py-2"
          aria-label="Main navigation"
        >
          {items.map((item) => {
            const Icon = item.icon
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                onClick={() => setMobileOpen(false)}
                className={navLinkClass}
              >
                <Icon className="h-[18px] w-[18px] shrink-0" />
                <span className="truncate">{t(item.labelKey)}</span>
              </NavLink>
            )
          })}
        </nav>

        <div className="border-t border-[var(--border)] p-3">
          <NavLink
            to="/dashboard/settings"
            onClick={() => setMobileOpen(false)}
            className={(state) => cn(navLinkClass(state), 'mb-0.5')}
          >
            <Settings className="h-[18px] w-[18px] shrink-0" />
            <span>{t('nav.settings')}</span>
          </NavLink>
          <button
            type="button"
            onClick={() => void handleLogout()}
            className="flex w-full cursor-pointer items-center gap-3 rounded-xl px-3 py-2 text-sm font-medium text-[var(--muted-foreground)] transition-colors hover:bg-red-50 hover:text-red-700 dark:hover:bg-red-950/50 dark:hover:text-red-300"
          >
            <LogOut className="h-[18px] w-[18px] shrink-0" />
            <span>{t('nav.logout')}</span>
          </button>
        </div>
      </aside>

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b border-[var(--border)] bg-[var(--card)]/80 px-4 backdrop-blur-md sm:px-6">
          <div className="flex min-w-0 items-center gap-3">
            <Button
              type="button"
              variant="outline"
              size="icon"
              className="lg:hidden"
              onClick={() => setMobileOpen(true)}
              aria-label="Open menu"
            >
              <Menu className="h-5 w-5" />
            </Button>
            <span className="truncate text-sm font-medium text-[var(--muted-foreground)]">
              {t('app.subtitle')}
            </span>
          </div>

          <div className="flex items-center gap-2">
            <NavLink
              to="/dashboard/notifications"
              aria-label={t('notifications.title')}
              className={({ isActive }) =>
                cn(
                  'inline-flex h-9 w-9 items-center justify-center rounded-lg border transition-colors',
                  isActive
                    ? 'border-[var(--primary)]/40 bg-[var(--primary-soft)] text-[var(--primary)]'
                    : 'border-[var(--border)] bg-[var(--card)] text-[var(--foreground)] hover:bg-[var(--muted)]',
                )
              }
            >
              <Bell className="h-4 w-4" />
            </NavLink>

            <select
              aria-label={t('controls.language')}
              value={i18n.language}
              onChange={(e) => void i18n.changeLanguage(e.target.value)}
              className="h-9 rounded-lg border border-[var(--border)] bg-[var(--card)] px-2 text-xs font-semibold uppercase transition-colors hover:bg-[var(--muted)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--ring)]"
            >
              {SUPPORTED_LANGUAGES.map((lng) => (
                <option key={lng} value={lng}>
                  {lng.toUpperCase()}
                </option>
              ))}
            </select>

            <Button
              type="button"
              variant="outline"
              size="icon"
              onClick={toggleTheme}
              aria-label={
                theme === 'dark' ? t('controls.themeLight') : t('controls.themeDark')
              }
            >
              {theme === 'dark' ? (
                <Sun className="h-4 w-4" />
              ) : (
                <Moon className="h-4 w-4" />
              )}
            </Button>

            <div className="ml-1 hidden items-center gap-2.5 border-l border-[var(--border)] pl-3 sm:flex">
              <div className="text-right">
                <p className="text-sm font-medium leading-tight">{displayName}</p>
                <p className="text-xs text-[var(--muted-foreground)]">{user.login_id}</p>
              </div>
              <span
                aria-hidden="true"
                className="flex h-9 w-9 items-center justify-center rounded-full bg-gradient-to-br from-[var(--primary)] to-[var(--accent)] text-xs font-semibold text-white"
              >
                {initials}
              </span>
            </div>
          </div>
        </header>

        <main className="animate-rise-in mx-auto w-full max-w-7xl flex-1 p-4 sm:p-6 lg:p-8">
          {children ?? <Outlet />}
        </main>
      </div>
    </div>
  )
}
