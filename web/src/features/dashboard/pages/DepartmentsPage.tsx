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

type DepartmentType = "faculty" | "serviceDepartment"
type AccessScope = "ownDepartment" | "byPermissions"
type RoleKey = "administrator" | "teacher" | "departmentStaff"

interface DepartmentRow {
  id: string
  name: string
  type: DepartmentType
  accessScope: AccessScope
  role: RoleKey
}

// TODO: replace with real data. The backend has no departments list or
// summary endpoint yet. Placeholder values from Figma; totals are derived.
const overview = {
  faculties: 8,
  serviceDepartments: 4,
  teachers: 148,
  staff: 38,
  webRoles: 3,
} as const

// TODO: replace with real data. Department names come from the backend and
// are not translated; type, access scope and role are translated by key.
const departments: readonly DepartmentRow[] = [
  {
    id: "1",
    name: "Dasturiy injiniring",
    type: "faculty",
    accessScope: "ownDepartment",
    role: "departmentStaff",
  },
  {
    id: "2",
    name: "Kompyuter injiniringi",
    type: "faculty",
    accessScope: "ownDepartment",
    role: "departmentStaff",
  },
  {
    id: "3",
    name: "Kiberxavfsizlik",
    type: "faculty",
    accessScope: "ownDepartment",
    role: "departmentStaff",
  },
  {
    id: "4",
    name: "O‘quv bo‘limi",
    type: "serviceDepartment",
    accessScope: "byPermissions",
    role: "departmentStaff",
  },
]

export function DepartmentsPage() {
  const { t } = useTranslation("common")
  const { number } = useFormatters()
  const [query, setQuery] = useState("")

  // Derived from the data, not hardcoded.
  const departmentCount = overview.faculties + overview.serviceDepartments
  const staffTotal = overview.teachers + overview.staff

  const visibleDepartments = useMemo(() => {
    const q = query.trim().toLowerCase()
    if (!q) return departments

    return departments.filter((department) =>
      department.name.toLowerCase().includes(q),
    )
  }, [query])

  const columns = useMemo<DataTableColumn<DepartmentRow>[]>(() => {
    const typeLabel = (row: DepartmentRow) =>
      t(`dashboard.departments.types.${row.type}`)
    const scopeLabel = (row: DepartmentRow) =>
      t(`dashboard.departments.accessScopes.${row.accessScope}`)
    // Role names are shared with the Users page.
    const roleLabel = (row: DepartmentRow) =>
      t(`dashboard.users.roles.${row.role}`)

    return [
      {
        id: "department",
        header: t("dashboard.departments.table.columns.department"),
        cell: (row) => row.name,
        sortValue: (row) => row.name,
      },
      {
        id: "type",
        header: t("dashboard.departments.table.columns.type"),
        cell: typeLabel,
        sortValue: typeLabel,
      },
      {
        id: "scope",
        header: t("dashboard.departments.table.columns.scope"),
        cell: scopeLabel,
        sortValue: scopeLabel,
      },
      {
        id: "role",
        header: t("dashboard.departments.table.columns.role"),
        cell: roleLabel,
        sortValue: roleLabel,
      },
      {
        id: "action",
        header: t("dashboard.departments.table.columns.action"),
        cell: (row) => (
          // Route does not exist in the router yet.
          <TableActionLink
            to={`/dashboard/departments/${row.id}/edit`}
            ariaLabel={`${t("dashboard.departments.table.edit")}: ${row.name}`}
          >
            {t("dashboard.departments.table.edit")}
          </TableActionLink>
        ),
      },
    ]
  }, [t])

  return (
    <DashboardLayout>
      <div className="flex flex-col gap-5 px-4 py-4 sm:px-5">
        <PageHeader
          title={t("dashboard.departments.title")}
          subtitle={t("dashboard.departments.subtitle")}
          action={
            // Route does not exist in the router yet.
            <Link to="/dashboard/departments/new" className={primaryLinkClass}>
              <Plus aria-hidden className="size-4" />
              {t("dashboard.departments.add")}
            </Link>
          }
        />

        <StatGrid label={t("dashboard.departments.stats.label")}>
          <StatCard
            label={t("dashboard.departments.stats.departments")}
            value={number(departmentCount)}
          >
            <span>
              {t("dashboard.departments.stats.departmentsBreakdown", {
                faculties: number(overview.faculties),
                services: number(overview.serviceDepartments),
              })}
            </span>
          </StatCard>

          <StatCard
            label={t("dashboard.departments.stats.staff")}
            value={number(staffTotal)}
          >
            <span>
              {t("dashboard.departments.stats.staffBreakdown", {
                teachers: number(overview.teachers),
                staff: number(overview.staff),
              })}
            </span>
          </StatCard>

          <StatCard
            label={t("dashboard.departments.stats.webRoles")}
            value={number(overview.webRoles)}
          >
            <span>{t("dashboard.departments.stats.webRolesNote")}</span>
          </StatCard>

          <StatCard
            label={t("dashboard.departments.stats.scope")}
            value={t("dashboard.departments.stats.scopeValue")}
          >
            <span>{t("dashboard.departments.stats.scopeNote")}</span>
          </StatCard>
        </StatGrid>

        <SearchableTableCard
          label={t("dashboard.departments.table.label")}
          query={query}
          onQueryChange={setQuery}
          searchPlaceholder={t("dashboard.departments.table.search")}
        >
          <DataTable
            columns={columns}
            data={visibleDepartments}
            getRowId={(row) => row.id}
            caption={t("dashboard.departments.table.label")}
            emptyMessage={t("dashboard.departments.table.empty")}
          />
        </SearchableTableCard>
      </div>
    </DashboardLayout>
  )
}