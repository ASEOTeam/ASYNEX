import { Plus } from "lucide-react"
import { useTranslation } from "react-i18next"
import { Link } from "react-router-dom"

import { DashboardLayout } from "@/features/dashboard/components/DashboardLayout"
import { PageHeader } from "@/features/dashboard/components/PageHeader"
import {
  StatCard,
  StatGrid,
} from "@/features/dashboard/components/StatCard"
import {
  ratioPercent,
  useFormatters,
} from "@/features/dashboard/lib/format"
import { primaryLinkClass } from "@/features/dashboard/lib/styles"

// TODO: replace with real data (department-scoped students summary).
// Placeholder values from Figma; active + pending = total.
const overview = {
  departmentName: "Dasturiy injiniring",
  total: 2480,
  groupCount: 28,
  cohortYears: "2020–2026",
  active: 2312,
  pending: 168,
  graduating: 620,
  academicYear: "2025–2026",
} as const

export function StudentsPage() {
  const { t } = useTranslation("common")
  const { number, decimal } = useFormatters()

  // Share of accounts that are already active, computed from the data.
  const activePercent = ratioPercent(overview.active, overview.total)

  return (
    <DashboardLayout>
      <div className="flex flex-col gap-5 px-4 py-4 sm:px-5">
        <PageHeader
          title={t("dashboard.students.title")}
          subtitle={`${overview.departmentName} · ${t("dashboard.students.scopeNote")}`}
          action={
            // Route does not exist in the router yet.
            <Link to="/dashboard/students/new" className={primaryLinkClass}>
              <Plus aria-hidden className="size-4" />
              {t("dashboard.students.add")}
            </Link>
          }
        />

        <StatGrid label={t("dashboard.students.stats.label")}>
          <StatCard
            label={t("dashboard.students.stats.total")}
            value={number(overview.total)}
          >
            <span>
              {t("dashboard.students.stats.groupsCount", {
                n: number(overview.groupCount),
              })}{" "}
              · {overview.cohortYears}
            </span>
          </StatCard>

          <StatCard
            label={t("dashboard.students.stats.active")}
            value={number(overview.active)}
          >
            <span>
              {t("dashboard.students.stats.activatedPercent", {
                value: decimal(activePercent),
              })}
            </span>
          </StatCard>

          <StatCard
            label={t("dashboard.students.stats.pending")}
            value={number(overview.pending)}
          >
            <span>{t("dashboard.students.stats.pendingNote")}</span>
          </StatCard>

          <StatCard
            label={t("dashboard.students.stats.graduating")}
            value={number(overview.graduating)}
          >
            <span>
              {t("dashboard.students.stats.academicYear", { year: overview.academicYear })}
            </span>
          </StatCard>
        </StatGrid>
      </div>
    </DashboardLayout>
  )
}