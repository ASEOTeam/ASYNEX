import { useMemo, useState } from "react"
import { Plus } from "lucide-react"
import { useTranslation } from "react-i18next"
import { Link } from "react-router-dom"

import {
  DataTable,
  type DataTableColumn,
} from "@/features/dashboard/components/DataTable"
import { DashboardLayout } from "@/features/dashboard/components/DashboardLayout"
import { PageHeader } from "@/features/dashboard/components/PageHeader"
import { SearchableTableCard } from "@/features/dashboard/components/SearchableTableCard"
import {
  StatCard,
  StatGrid,
} from "@/features/dashboard/components/StatCard"
import { TableActionLink } from "@/features/dashboard/components/TableActionLink"
import { useFormatters } from "@/features/dashboard/lib/format"
import { primaryLinkClass } from "@/features/dashboard/lib/styles"

type UserRole = "administrator" | "teacher" | "departmentStaff"
type AccountStatus = "active" | "pending" | "blocked"

interface UserRow {
  id: string
  name: string
  email: string
  role: UserRole
  department: string
  status: AccountStatus
}

// TODO: replace with real data. The backend has no users summary endpoint yet.
// Placeholder values from Figma. Total and role count are derived below.
const overview = {
  teachers: 148,
  staff: 38,
  webRoles: ["Administrator", "Xodim", "O‘qituvchi"],
} as const

// TODO: replace with real data. Names and departments come from the backend
// and are not translated; role and account status are translated by key.
// Emails are placeholders (only used by the search box).
const users: readonly UserRow[] = [
  {
    id: "1",
    name: "Dilshod Karimov",
    email: "d.karimov@tatu.uz",
    role: "administrator",
    department: "Universitet boshqaruvi",
    status: "active",
  },
  {
    id: "2",
    name: "Umida Ahmedova",
    email: "u.ahmedova@tatu.uz",
    role: "teacher",
    department: "Dasturiy injiniring",
    status: "active",
  },
  {
    id: "3",
    name: "Sardor Ismoilov",
    email: "s.ismoilov@tatu.uz",
    role: "teacher",
    department: "Dasturiy injiniring",
    status: "active",
  },
  {
    id: "4",
    name: "Nodira Karimova",
    email: "n.karimova@tatu.uz",
    role: "departmentStaff",
    department: "Dasturiy injiniring",
    status: "active",
  },
]

export function UsersPage() {
  const { t } = useTranslation("common")
  const { number } = useFormatters()
  const [query, setQuery] = useState("")

  // Derived from the data, not hardcoded.
  const total = overview.teachers + overview.staff
  const roleCount = overview.webRoles.length

  const visibleUsers = useMemo(() => {
    const q = query.trim().toLowerCase()
    if (!q) return users

    return users.filter((user) =>
      `${user.name} ${user.email}`.toLowerCase().includes(q),
    )
  }, [query])

  const columns = useMemo<DataTableColumn<UserRow>[]>(() => {
    const roleLabel = (user: UserRow) =>
      t(`dashboard.users.roles.${user.role}`)
    const statusLabel = (user: UserRow) =>
      t(`dashboard.users.accountStatus.${user.status}`)

    return [
      {
        id: "user",
        header: t("dashboard.users.table.columns.user"),
        cell: (user) => user.name,
        sortValue: (user) => user.name,
      },
      {
        id: "role",
        header: t("dashboard.users.table.columns.role"),
        cell: roleLabel,
        sortValue: roleLabel,
      },
      {
        id: "department",
        header: t("dashboard.users.table.columns.department"),
        cell: (user) => user.department,
        sortValue: (user) => user.department,
      },
      {
        id: "status",
        header: t("dashboard.users.table.columns.status"),
        cell: statusLabel,
        sortValue: statusLabel,
      },
      {
        id: "action",
        header: t("dashboard.users.table.columns.action"),
        cell: (user) => (
          // Route does not exist in the router yet.
          <TableActionLink
            to={`/dashboard/users/${user.id}/edit`}
            ariaLabel={`${t("dashboard.users.table.edit")}: ${user.name}`}
          >
            {t("dashboard.users.table.edit")}
          </TableActionLink>
        ),
      },
    ]
  }, [t])

  return (
    <DashboardLayout>
      <div className="flex flex-col gap-5 px-4 py-4 sm:px-5">
        <PageHeader
          title={t("dashboard.users.title")}
          subtitle={t("dashboard.users.subtitle")}
          action={
            // Route does not exist in the router yet.
            <Link to="/dashboard/users/new" className={primaryLinkClass}>
              <Plus aria-hidden className="size-4" />
              {t("dashboard.users.add")}
            </Link>
          }
        />

        <StatGrid label={t("dashboard.users.stats.label")}>
          <StatCard
            label={t("dashboard.users.stats.total")}
            value={number(total)}
          >
            <span>
              {t("dashboard.users.stats.breakdown", {
                teachers: number(overview.teachers),
                staff: number(overview.staff),
              })}
            </span>
          </StatCard>

          <StatCard
            label={t("dashboard.users.stats.teachers")}
            value={number(overview.teachers)}
          >
            <span>{t("dashboard.users.stats.teachersNote")}</span>
          </StatCard>

          <StatCard
            label={t("dashboard.users.stats.staff")}
            value={number(overview.staff)}
          >
            <span>{t("dashboard.users.stats.staffNote")}</span>
          </StatCard>

          <StatCard
            label={t("dashboard.users.stats.webRoles")}
            value={number(roleCount)}
          >
            <span>{overview.webRoles.join(" · ")}</span>
          </StatCard>
        </StatGrid>

        <SearchableTableCard
          label={t("dashboard.users.table.label")}
          query={query}
          onQueryChange={setQuery}
          searchPlaceholder={t("dashboard.users.table.search")}
        >
          <DataTable
            columns={columns}
            data={visibleUsers}
            getRowId={(user) => user.id}
            caption={t("dashboard.users.table.label")}
            emptyMessage={t("dashboard.users.table.empty")}
          />
        </SearchableTableCard>
      </div>
    </DashboardLayout>
  )
}