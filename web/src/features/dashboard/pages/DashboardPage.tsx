import { ArrowRight, ArrowUp } from "lucide-react"
import { useTranslation } from "react-i18next"
import { Link } from "react-router-dom"
import { Bar, BarChart, CartesianGrid, XAxis, YAxis } from "recharts"

import {
  ChartContainer,
  ChartTooltip,
  ChartTooltipContent,
  type ChartConfig,
} from "@/components/ui/chart"
import { cn } from "@/lib/utils"

import { DashboardLayout } from "../components/DashboardLayout"
import { PageHeader } from "../components/PageHeader"
import { StatCard, StatGrid } from "../components/StatCard"
import { useFormatters } from "../lib/format"
import {
  cardClass,
  focusRing,
  primaryLinkClass,
  successText,
} from "../lib/styles"

// TODO: replace with real data. These are the Figma placeholder values.
const overview = {
  semester: "autumn",
  week: 12,
  attendanceRate: 94.2,
} as const

// TODO: replace with real data. The backend has no summary endpoint yet.
const stats = {
  students: { value: 2480, growthPercent: 12 },
  groups: { value: 28, detail: "2020–2026 · A, B, C, D" },
  sessions: { value: 124, onTime: 112 },
  requests: { value: 18, inReview: 6 },
} as const

// TODO: replace with real data. `value` scale is a placeholder (Figma bar
// heights); `current: true` marks the highlighted (today's) bar.
const weeklyAttendance = {
  from: "2025-11-09",
  to: "2025-11-15",
  average: 94.2,
  changePercent: 2.4,
  days: [
    { day: "mon", value: 65 },
    { day: "tue", value: 90 },
    { day: "wed", value: 77 },
    { day: "thu", value: 100, current: true },
    { day: "fri", value: 84 },
    { day: "sat", value: 50 },
    { day: "sun", value: 31 },
  ],
} as const

// TODO: replace with real data (announcements / schedule changes).
const attentionItems = [
  {
    id: "room-change",
    title: "Dars xonasi o‘zgardi",
    details: ["Dasturlash · 302 → 405-xona", "23A guruhi · Bugun, 10:30"],
    tone: "accent",
    to: "/dashboard/announcements",
  },
  {
    id: "final-schedule",
    title: "Yakuniy nazorat jadvali",
    details: ["Yangi e’lon · 15 daqiqa oldin"],
    tone: "default",
    to: "/dashboard/announcements",
  },
] as const

// Routes below do not exist in the router yet.
const quickLinks = [
  { key: "teachers", to: "/dashboard/teachers" },
  { key: "subjectsRooms", to: "/dashboard/subjects-rooms" },
  { key: "schedule", to: "/dashboard/schedule" },
  { key: "attendanceGrades", to: "/dashboard/attendance-grades" },
] as const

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
  const { t } = useTranslation("common")
  const { decimal } = useFormatters()

  const rate = decimal(attendanceRate)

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

interface OverviewStatsProps {
  students: { value: number; growthPercent: number }
  groups: { value: number; detail: string }
  sessions: { value: number; onTime: number }
  requests: { value: number; inReview: number }
}

function OverviewStats({
  students,
  groups,
  sessions,
  requests,
}: OverviewStatsProps) {
  const { t } = useTranslation("common")
  const { number } = useFormatters()

  return (
    <StatGrid label={t("dashboard.home.stats.label")}>
      <StatCard
        label={t("dashboard.home.stats.students")}
        value={number(students.value)}
      >
        <ArrowUp aria-hidden className="size-3" />
        <span>{number(students.growthPercent)}%</span>
        <span>{t("dashboard.home.stats.vsPreviousTerm")}</span>
      </StatCard>

      <StatCard
        label={t("dashboard.home.stats.groups")}
        value={number(groups.value)}
      >
        <span>{groups.detail}</span>
      </StatCard>

      <StatCard
        label={t("dashboard.home.stats.sessions")}
        value={number(sessions.value)}
      >
        <span>
          {t("dashboard.home.stats.onTime", { n: number(sessions.onTime) })}
        </span>
      </StatCard>

      <StatCard
        label={t("dashboard.home.stats.requests")}
        value={number(requests.value)}
      >
        <span>
          {t("dashboard.home.stats.inReview", {
            n: number(requests.inReview),
          })}
        </span>
      </StatCard>
    </StatGrid>
  )
}

type WeekdayKey = "mon" | "tue" | "wed" | "thu" | "fri" | "sat" | "sun"

interface WeeklyAttendanceProps {
  from: string
  to: string
  average: number
  changePercent: number
  days: readonly { day: WeekdayKey; value: number; current?: boolean }[]
}

function WeeklyAttendanceCard({
  from,
  to,
  average,
  changePercent,
  days,
}: WeeklyAttendanceProps) {
  const { t } = useTranslation("common")
  const { number, decimal, dateRange } = useFormatters()
  const range = dateRange(from, to)

  const chartConfig = {
    value: {
      label: t("dashboard.home.weekly.series"),
      color: "var(--login-accent)",
    },
    soft: {
      label: t("dashboard.home.weekly.series"),
      theme: {
        light: "color-mix(in oklab, var(--login-accent) 15%, transparent)",
        dark: "color-mix(in oklab, var(--login-accent) 30%, transparent)",
      },
    },
  } satisfies ChartConfig

  // Highlight is set per row (`fill`), no <Cell> needed.
  const data = days.map((d) => ({
    ...d,
    label: t(`dashboard.home.weekly.days.${d.day}`),
    fill: d.current ? "var(--color-value)" : "var(--color-soft)",
  }))

  return (
    <section
      aria-labelledby="weekly-attendance-title"
      className={cn(cardClass, "relative p-5")}
    >
      <div className="flex items-baseline justify-between gap-3">
        <h2
          id="weekly-attendance-title"
          className="text-[17px] font-semibold tracking-tight"
        >
          {t("dashboard.home.weekly.title")}
        </h2>
        <p className="text-[13px] text-login-muted">{range}</p>
      </div>

      <ChartContainer config={chartConfig} className="mt-6 h-[210px] w-full">
        <BarChart
          data={data}
          margin={{ top: 8, right: 0, bottom: 0, left: 0 }}
          barCategoryGap="20%"
        >
          <CartesianGrid
            vertical={false}
            stroke="var(--login-border)"
            strokeOpacity={0.25}
            strokeDasharray="4 4"
          />
          <YAxis
            domain={[0, 100]}
            ticks={[0, 25, 50, 75, 100]}
            width={32}
            tickLine={false}
            axisLine={false}
            tick={{ fontSize: 11, fill: "var(--login-muted)" }}
          />
          <XAxis
            dataKey="label"
            tickLine={false}
            axisLine={false}
            tickMargin={12}
            tick={{ fontSize: 11, fill: "var(--login-muted)" }}
          />
          <ChartTooltip
            cursor={false}
            content={
              <ChartTooltipContent className="border-login-border/30 bg-login-field text-login-fg" />
            }
          />
          <Bar
            dataKey="value"
            fill="var(--color-soft)"
            radius={6}
            maxBarSize={56}
          />
        </BarChart>
      </ChartContainer>

      {/* Text alternative for the chart */}
      <table className="sr-only">
        <caption>{t("dashboard.home.weekly.title")}</caption>
        <tbody>
          {data.map((d) => (
            <tr key={d.day}>
              <th scope="row">{d.label}</th>
              <td>{number(d.value)}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <p
        className={cn(
          "mt-4 flex flex-wrap items-center gap-x-2 text-xs",
          successText,
        )}
      >
        <span>
          {t("dashboard.home.weekly.average", { value: decimal(average) })}
        </span>
        <span aria-hidden>·</span>
        <span className="inline-flex items-center gap-1">
          <ArrowUp aria-hidden className="size-3" />
          {decimal(changePercent)}%{" "}
          {t("dashboard.home.weekly.vsPreviousWeek")}
        </span>
      </p>
    </section>
  )
}

interface AttentionItem {
  id: string
  title: string
  details: readonly string[]
  tone: "accent" | "default"
  to: string
}

function AttentionCard({ items }: { items: readonly AttentionItem[] }) {
  const { t } = useTranslation("common")

  return (
    <section aria-labelledby="attention-title" className={cn(cardClass, "p-5")}>
      <h2
        id="attention-title"
        className="text-[17px] font-semibold tracking-tight"
      >
        {t("dashboard.home.attention.title")}
      </h2>

      {items.length === 0 ? (
        <p className="mt-4 text-[13px] text-login-muted">
          {t("dashboard.home.attention.empty")}
        </p>
      ) : (
        <ul className="mt-4 flex flex-col gap-4">
          {items.map((item) => (
            <li key={item.id}>
              <Link
                to={item.to}
                className={cn(
                  "rounded-sm text-[15px] underline-offset-4 hover:underline",
                  item.tone === "accent"
                    ? "font-semibold text-login-accent-text dark:text-white"
                    : "font-medium",
                  focusRing,
                )}
              >
                {item.title}
              </Link>
              <p className="mt-1.5 text-[13px] leading-snug text-login-muted">
                {item.details.map((line) => (
                  <span key={line} className="block">
                    {line}
                  </span>
                ))}
              </p>
            </li>
          ))}
        </ul>
      )}

      <Link
        to="/dashboard/announcements"
        className={cn(primaryLinkClass, "mt-5")}
      >
        {t("dashboard.home.attention.all")}
        <ArrowRight aria-hidden className="size-4" />
      </Link>
    </section>
  )
}

// export function DashboardPage() {
//   const { t } = useTranslation("common")
//   const { user } = useAuth()

//   if (!user) return null

//   return (
//     <DashboardLayout role={user.web_role}>
//       {/* Mavjud kontent */}
//     </DashboardLayout>
//   )
// }

export function DashboardPage() {
  const { t } = useTranslation("common")

  return (
    <DashboardLayout>
      <div className="flex flex-col gap-5 px-4 py-4 sm:px-5">
        <PageHeader
          title={t("dashboard.nav.home")}
          subtitle={t("dashboard.home.subtitle")}
          action={
            <Link to="/dashboard/schedule" className={primaryLinkClass}>
              {t("dashboard.home.links.schedule")}
              <ArrowRight aria-hidden className="size-4" />
            </Link>
          }
        />
        <QuickLinks />
        <OverviewHero {...overview} />
        <OverviewStats {...stats} />

        <div className="grid items-start gap-5 xl:grid-cols-[minmax(0,1.57fr)_minmax(0,1fr)]">
          <WeeklyAttendanceCard {...weeklyAttendance} />
          <AttentionCard items={attentionItems} />
        </div>
      </div>
    </DashboardLayout>
  )
}
