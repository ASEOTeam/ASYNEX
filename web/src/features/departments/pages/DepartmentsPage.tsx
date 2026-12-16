import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import {
  AlertCircle,
  Building2,
  Pencil,
  Power,
  Search,
  Users,
} from 'lucide-react'
import { ApiError } from '@/api/client'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import {
  listDepartments,
  updateDepartment,
  type DepartmentItem,
} from '@/features/departments/api/departmentsApi'
import { DepartmentFormDialog } from '@/features/departments/components/DepartmentFormDialog'
import { DepartmentMembersDialog } from '@/features/departments/components/DepartmentMembersDialog'
import { ConfirmationDialog } from '@/features/students/components/ConfirmationDialog'

export function DepartmentsPage() {
  const { t } = useTranslation()
  const queryClient = useQueryClient()

  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState<'true' | 'false' | ''>('')
  const [page, setPage] = useState(1)

  const [formOpen, setFormOpen] = useState(false)
  const [editingDept, setEditingDept] = useState<DepartmentItem | null>(null)
  const [membersDeptId, setMembersDeptId] = useState<string | null>(null)
  const [pendingToggleDept, setPendingToggleDept] =
    useState<DepartmentItem | null>(null)
  const [actionError, setActionError] = useState<string | null>(null)

  const deptsQuery = useQuery({
    queryKey: ['departments', 'list', search, statusFilter, page],
    queryFn: () =>
      listDepartments({
        search: search.trim() || undefined,
        is_active: statusFilter || undefined,
        page_size: 20,
        ...(page > 1 ? { page } : {}),
      } as Parameters<typeof listDepartments>[0]),
  })

  const toggleMutation = useMutation({
    mutationFn: (dept: DepartmentItem) =>
      updateDepartment(dept.id, { is_active: !dept.is_active }),
    onSuccess: () => {
      setPendingToggleDept(null)
      setActionError(null)
      void queryClient.invalidateQueries({ queryKey: ['departments'] })
    },
    onError: (err) => {
      setPendingToggleDept(null)
      setActionError(
        err instanceof ApiError ? err.message : t('departments.errors.unexpected'),
      )
    },
  })

  const departments = deptsQuery.data?.results ?? []
  const totalCount = deptsQuery.data?.count ?? 0
  const hasNext = Boolean(deptsQuery.data?.next)
  const hasPrevious = Boolean(deptsQuery.data?.previous)

  const getQueryErrorMessage = (err: unknown): string => {
    if (err instanceof ApiError) {
      if (err.status === 401) return t('auth.sessionExpired')
      if (err.status === 403) return t('departments.errors.forbidden')
      return err.message
    }
    return t('departments.errors.unexpected')
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-foreground">
            {t('departments.title')}
          </h1>
          <p className="text-sm text-muted-foreground">
            {t('departments.subtitle')}
          </p>
        </div>

        <Button
          type="button"
          onClick={() => {
            setEditingDept(null)
            setFormOpen(true)
          }}
        >
          <Building2 className="h-4 w-4" />
          {t('departments.actions.create')}
        </Button>
      </div>

      {actionError && (
        <div
          role="alert"
          className="flex items-start gap-2 rounded-md border border-destructive/40 bg-destructive/10 p-3 text-sm text-destructive"
        >
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
          <span>{actionError}</span>
        </div>
      )}

      <Card>
        <CardHeader>
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <CardTitle>{t('departments.directory.title')}</CardTitle>
              <CardDescription>
                {t('departments.directory.totalCount', { count: totalCount })}
              </CardDescription>
            </div>
            <Badge variant="success">{t('dashboard.apiReady')}</Badge>
          </div>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-3 sm:grid-cols-2">
            <div className="relative">
              <Search className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
              <Input
                aria-label={t('staffTeachers.filters.search')}
                placeholder={t('departments.filters.searchPlaceholder')}
                className="pl-9"
                value={search}
                onChange={(e) => {
                  setSearch(e.target.value)
                  setPage(1)
                }}
              />
            </div>

            <select
              aria-label={t('staffTeachers.filters.status')}
              value={statusFilter}
              onChange={(e) => {
                setStatusFilter(e.target.value as 'true' | 'false' | '')
                setPage(1)
              }}
              className="flex h-10 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
            >
              <option value="">{t('staffTeachers.filters.allStatuses')}</option>
              <option value="true">{t('staffTeachers.status.active')}</option>
              <option value="false">{t('staffTeachers.status.inactive')}</option>
            </select>
          </div>

          {deptsQuery.isLoading ? (
            <p className="py-8 text-center text-sm text-muted-foreground">
              {t('departments.directory.loading')}
            </p>
          ) : deptsQuery.isError ? (
            <div
              role="alert"
              className="flex items-start gap-2 rounded-md border border-destructive/40 bg-destructive/10 p-4 text-sm text-destructive"
            >
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
              <span>{getQueryErrorMessage(deptsQuery.error)}</span>
            </div>
          ) : departments.length === 0 ? (
            <p className="py-8 text-center text-sm text-muted-foreground">
              {t('departments.directory.empty')}
            </p>
          ) : (
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>{t('departments.fields.code')}</TableHead>
                    <TableHead>{t('departments.fields.name')}</TableHead>
                    <TableHead>{t('staffTeachers.table.status')}</TableHead>
                    <TableHead className="text-right">
                      {t('staffTeachers.table.actions')}
                    </TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {departments.map((dept) => (
                    <TableRow key={dept.id}>
                      <TableCell className="font-mono font-semibold">
                        {dept.code}
                      </TableCell>
                      <TableCell>{dept.name}</TableCell>
                      <TableCell>
                        <Badge variant={dept.is_active ? 'success' : 'muted'}>
                          {dept.is_active
                            ? t('staffTeachers.status.active')
                            : t('staffTeachers.status.inactive')}
                        </Badge>
                      </TableCell>
                      <TableCell className="text-right">
                        <div className="flex justify-end gap-1.5">
                          <Button
                            type="button"
                            size="sm"
                            variant="outline"
                            aria-label={`${t('departments.actions.members')} ${dept.code}`}
                            onClick={() => setMembersDeptId(dept.id)}
                          >
                            <Users className="h-3.5 w-3.5" />
                            {t('departments.actions.members')}
                          </Button>
                          <Button
                            type="button"
                            size="sm"
                            variant="outline"
                            aria-label={`${t('staffTeachers.actions.edit')} ${dept.code}`}
                            onClick={() => {
                              setEditingDept(dept)
                              setFormOpen(true)
                            }}
                          >
                            <Pencil className="h-3.5 w-3.5" />
                            {t('staffTeachers.actions.edit')}
                          </Button>
                          <Button
                            type="button"
                            size="sm"
                            variant={dept.is_active ? 'outline' : 'default'}
                            onClick={() => setPendingToggleDept(dept)}
                            disabled={toggleMutation.isPending}
                          >
                            <Power className="h-3.5 w-3.5" />
                            {dept.is_active
                              ? t('staffTeachers.actions.deactivate')
                              : t('staffTeachers.actions.activate')}
                          </Button>
                        </div>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          )}

          {(hasPrevious || hasNext) && (
            <div className="flex items-center justify-between pt-2">
              <Button
                type="button"
                variant="outline"
                size="sm"
                disabled={!hasPrevious}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
              >
                {t('staffTeachers.pagination.previous')}
              </Button>
              <span className="text-xs text-muted-foreground">
                {t('staffTeachers.pagination.page', { page })}
              </span>
              <Button
                type="button"
                variant="outline"
                size="sm"
                disabled={!hasNext}
                onClick={() => setPage((p) => p + 1)}
              >
                {t('staffTeachers.pagination.next')}
              </Button>
            </div>
          )}
        </CardContent>
      </Card>

      <DepartmentFormDialog
        open={formOpen}
        onOpenChange={setFormOpen}
        editingDepartment={editingDept}
      />

      <DepartmentMembersDialog
        departmentId={membersDeptId}
        onClose={() => setMembersDeptId(null)}
      />

      <ConfirmationDialog
        open={pendingToggleDept !== null}
        onOpenChange={(open) => {
          if (!open && !toggleMutation.isPending) setPendingToggleDept(null)
        }}
        title={
          pendingToggleDept?.is_active
            ? t('departments.confirm.deactivateTitle')
            : t('departments.confirm.activateTitle')
        }
        description={
          pendingToggleDept?.is_active
            ? t('departments.confirm.deactivateDesc', {
                code: pendingToggleDept.code,
              })
            : t('departments.confirm.activateDesc', {
                code: pendingToggleDept?.code ?? '',
              })
        }
        confirmLabel={
          pendingToggleDept?.is_active
            ? t('staffTeachers.actions.deactivate')
            : t('staffTeachers.actions.activate')
        }
        cancelLabel={t('common.cancel')}
        onConfirm={() => {
          if (pendingToggleDept) toggleMutation.mutate(pendingToggleDept)
        }}
        isPending={toggleMutation.isPending}
        variant={pendingToggleDept?.is_active ? 'destructive' : 'default'}
      />
    </div>
  )
}
