import { ArrowRight } from "lucide-react"
import { useTranslation } from "react-i18next"
import { Link } from "react-router-dom"

import { cn } from "@/lib/utils"

import { DashboardLayout } from "../components/DashboardLayout"

// TODO: replace with real data. These are the Figma placeholder values.
const overview = {
  semester: "autumn",
  week: 12,
  attendanceRate: 94.2,
} as const

// Routes below do not exist in the router yet.
const quickLinks = [
  { key: "teachers", to: "/dashboard/teachers" },
  { key: "subjectsRooms", to: "/dashboard/subjects-rooms" },
  { key: "schedule", to: "/dashboard/schedule" },
  { key: "attendanceGrades", to: "/dashboard/attendance-grades" },
] as const

const focusRing =
  "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-login-accent-text"

function PageHeader() {
  const { t } = useTranslation("common")

  return (
    <div className="flex flex-wrap items-center justify-between gap-4">
      <div>
        <h1 className="text-2xl font-semibold leading-tight tracking-tight sm:text-[28px]">
          {t("dashboard.nav.home")}
        </h1>
        <p className="mt-1.5 text-[13px] text-login-muted">
          {t("dashboard.home.subtitle")}
        </p>
      </div>

      <Link
        to="/dashboard/schedule"
        className={cn(
          "inline-flex h-10 items-center gap-2 rounded-[10px] bg-login-accent px-[18px] text-[13px] font-semibold text-white transition-colors hover:bg-login-accent/90",
          focusRing,
        )}
      >
        {t("dashboard.home.links.schedule")}
        <ArrowRight aria-hidden className="size-4" />
      </Link>
    </div>
  )
}

function QuickLinks() {
  const { t } = useTranslation("common")

  return (
    <nav
      aria-label={t("dashboard.home.quickLinksLabel")}
      className="flex flex-wrap items-center gap-x-[22px] bg-[#F5F7FB] gap-y-1 rounded-[8px] border border-transparent px-4 py-2.5 dark:border-login-border/40 dark:bg-login-form"
    >
      {quickLinks.map(({ key, to }) => (
        <Link
          key={key}
          to={to}
          className={cn(
            "inline-flex items-center gap-1.5 rounded-sm text-[13px] font-medium leading-[1.3] text-login-accent-text hover:underline underline-offset-4 dark:text-white",
            focusRing,
          )}
        >
          {t(`dashboard.home.links.${key}`)}
          <ArrowRight aria-hidden className="size-3.5" />
        </Link>
      ))}
    </nav>
  )
}

interface OverviewHeroProps {
  semester: "autumn" | "spring"
  week: number
  attendanceRate: number
}

function OverviewHero({ semester, week, attendanceRate }: OverviewHeroProps) {
  const { t, i18n } = useTranslation("common")

  const rate = new Intl.NumberFormat(i18n.language, {
    minimumFractionDigits: 1,
    maximumFractionDigits: 1,
  }).format(attendanceRate)

  return (
    <section
      aria-labelledby="overview-title"
      className="flex flex-wrap items-center justify-between gap-x-8 gap-y-5 rounded-[16px] border border-login-brand-surface bg-login-brand px-6 py-[22px] text-login-brand-fg dark:bg-login-form"
    >
      <div className="min-w-0 max-w-2xl">
        <p className="inline-flex h-[22px] items-center bg-[#F5F7FB] rounded-[6px] px-2.5 text-xs font-semibold text-login-accent-text dark:bg-neutral-800 dark:text-white">
          {t(`dashboard.home.semester.${semester}`)} ·{" "}
          {t("dashboard.home.week", { week })}
        </p>

        <h2
          id="overview-title"
          className="mt-3.5 text-2xl font-semibold leading-tight tracking-tight"
        >
          {t("dashboard.home.headline")}
        </h2>

        <p className="mt-2.5 text-[13px] leading-snug text-login-brand-muted">
          {t("dashboard.home.description")}
        </p>
      </div>

      <dl className="flex flex-col-reverse gap-2 sm:text-right">
        <dt className="text-xs text-login-brand-muted">
          {t("dashboard.home.attendance")}
        </dt>
        <dd className="text-[44px] font-semibold leading-none tracking-tight tabular-nums">
          {rate}%
        </dd>
      </dl>
    </section>
  )
}

export function DashboardPage() {
  return (
    <DashboardLayout>
      <div className="flex flex-col gap-5 px-4 py-4 sm:px-5">
        <PageHeader />
        <QuickLinks />
        <OverviewHero {...overview} />
      </div>
    </DashboardLayout>
  )
}