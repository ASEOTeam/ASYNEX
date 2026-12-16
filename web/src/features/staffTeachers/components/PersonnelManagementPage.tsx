import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import {
  AlertCircle,
  Eye,
  Pencil,
  Power,
  Search,
  UserPlus,
} from 'lucide-react'
import { ApiError } from '@/api/client'
import type { AuthUser } from '@/api/types'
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
import { useAuth } from '@/features/auth/hooks/useAuth'
import {
  activateUser,
  deactivateUser,
  listDepartments,
  listUsers,
  type PersonnelUserType,
} from '@/features/staffTeachers/api/staffTeachersApi'
import { PersonnelDetailDialog } from '@/features/staffTeachers/components/PersonnelDetailDialog'
import { PersonnelFormDialog } from '@/features/staffTeachers/components/PersonnelFormDialog'
import { ConfirmationDialog } from '@/features/students/components/ConfirmationDialog'

interface PersonnelManagementPageProps {
  kind: PersonnelUserType
}

export function PersonnelManagementPage({
  kind,
}: PersonnelManagementPageProps) {
  const { t } = useTranslation()
  const { user: currentUser } = useAuth()
  const queryClient = useQueryClient()

  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState<'true' | 'false' | ''>('')
  const [deptFilter, setDeptFilter] = useState('')
  const [page, setPage] = useState(1)

  const [formOpen, setFormOpen] = useState(false)
  const [editingUser, setEditingUser] = useState<AuthUser | null>(null)
  const [detailUserId, setDetailUserId] = useState<string | null>(null)
  const [pendingToggleUser, setPendingToggleUser] = useState<AuthUser | null>(
    null,
  )
  const [actionError, setActionError] = useState<string | null>(null)

  const departmentsQuery = useQuery({
    queryKey: ['personnel', 'departments'],
    queryFn: () => listDepartments({ is_active: 'true', page_size: 100 }),
  })

  const usersQuery = useQuery({
    queryKey: [
      'personnel',
      'list',
      kind,
      search,
      statusFilter,
      deptFilter,
      page,
    ],
    queryFn: () =>
      listUsers({
        user_type: kind,
        search: search.trim() || undefined,
        is_active: statusFilter || undefined,
        department: deptFilter || undefined,
        page,
        page_size: 20,
      }),
  })

  const toggleStatusMutation = useMutation({
    mutationFn: (target: AuthUser) =>
      target.is_active ? deactivateUser(target.id) : activateUser(target.id),
    onSuccess: () => {
      setPendingToggleUser(null)
      setActionError(null)
      void queryClient.invalidateQueries({ queryKey: ['personnel'] })
    },
    onError: (err) => {
      setPendingToggleUser(null)
      setActionError(
        err instanceof ApiError ? err.message : t('staffTeachers.errors.unexpected'),
      )
    },
  })

  const departments = departmentsQuery.data?.results ?? []
  const users = usersQuery.data?.results ?? []
  const totalCount = usersQuery.data?.count ?? 0
  const hasNext = Boolean(usersQuery.data?.next)
  const hasPrevious = Boolean(usersQuery.data?.previous)

  const titleKey =
    kind === 'staff' ? 'staffTeachers.staffTitle' : 'staffTeachers.teacherTitle'
  const subtitleKey =
    kind === 'staff'
      ? 'staffTeachers.staffSubtitle'
      : 'staffTeachers.teacherSubtitle'

  const getQueryErrorMessage = (err: unknown): string => {
    if (err instanceof ApiError) {
      if (err.status === 401) return t('auth.sessionExpired')
      if (err.status === 403) return t('staffTeachers.errors.forbidden')
      return err.message
    }
    return t('staffTeachers.errors.unexpected')
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-foreground">
            {t(titleKey)}
          </h1>
          <p className="text-sm text-muted-foreground">{t(subtitleKey)}</p>
        </div>

        <Button
          type="button"
          onClick={() => {
            setEditingUser(null)
            setFormOpen(true)
          }}
        >
          <UserPlus className="h-4 w-4" />
          {kind === 'staff'
            ? t('staffTeachers.actions.createStaff')
            : t('staffTeachers.actions.createTeacher')}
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
              <CardTitle>{t('staffTeachers.directory.title')}</CardTitle>
              <CardDescription>
                {t('staffTeachers.directory.totalCount', { count: totalCount })}
              </CardDescription>
            </div>
            <Badge variant="success">{t('dashboard.apiReady')}</Badge>
          </div>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-3 md:grid-cols-3">
            <div className="relative">
              <Search className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
              <Input
                aria-label={t('staffTeachers.filters.search')}
                placeholder={t('staffTeachers.filters.searchPlaceholder')}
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

            <select
              aria-label={t('staffTeachers.filters.department')}
              value={deptFilter}
              onChange={(e) => {
                setDeptFilter(e.target.value)
                setPage(1)
              }}
              className="flex h-10 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
            >
              <option value="">
                {t('staffTeachers.filters.allDepartments')}
              </option>
              {departments.map((dept) => (
                <option key={dept.id} value={dept.code}>
                  {dept.code} — {dept.name}
                </option>
              ))}
            </select>
          </div>

          {usersQuery.isLoading ? (
            <p className="py-8 text-center text-sm text-muted-foreground">
              {t('staffTeachers.directory.loading')}
            </p>
          ) : usersQuery.isError ? (
            <div
              role="alert"
              className="flex items-start gap-2 rounded-md border border-destructive/40 bg-destructive/10 p-4 text-sm text-destructive"
            >
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
              <span>{getQueryErrorMessage(usersQuery.error)}</span>
            </div>
          ) : users.length === 0 ? (
            <p className="py-8 text-center text-sm text-muted-foreground">
              {t('staffTeachers.directory.empty')}
            </p>
          ) : (
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>{t('auth.loginId')}</TableHead>
                    <TableHead>{t('staffTeachers.detail.fullName')}</TableHead>
                    <TableHead>{t('dashboard.departments')}</TableHead>
                    <TableHead>{t('staffTeachers.table.status')}</TableHead>
                    <TableHead className="text-right">
                      {t('staffTeachers.table.actions')}
                    </TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {users.map((row) => {
                    const fullName = [row.first_name, row.last_name]
                      .filter(Boolean)
                      .join(' ')
                    const isSelf = currentUser?.id === row.id

                    return (
                      <TableRow key={row.id}>
                        <TableCell className="font-mono font-medium">
                          {row.login_id}
                        </TableCell>
                        <TableCell>{fullName || '—'}</TableCell>
                        <TableCell>
                          <div className="flex flex-wrap gap-1">
                            {row.memberships.length > 0 ? (
                              row.memberships.map((m) => (
                                <Badge key={m.department_id} variant="muted">
                                  {m.department_code}
                                </Badge>
                              ))
                            ) : (
                              <span className="text-xs text-muted-foreground">
                                —
                              </span>
                            )}
                          </div>
                        </TableCell>
                        <TableCell>
                          <Badge variant={row.is_active ? 'success' : 'muted'}>
                            {row.is_active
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
                              aria-label={`${t('staffTeachers.actions.details')} ${row.login_id}`}
                              onClick={() => setDetailUserId(row.id)}
                            >
                              <Eye className="h-3.5 w-3.5" />
                              {t('staffTeachers.actions.details')}
                            </Button>
                            <Button
                              type="button"
                              size="sm"
                              variant="outline"
                              aria-label={`${t('staffTeachers.actions.edit')} ${row.login_id}`}
                              onClick={() => {
                                setEditingUser(row)
                                setFormOpen(true)
                              }}
                            >
                              <Pencil className="h-3.5 w-3.5" />
                              {t('staffTeachers.actions.edit')}
                            </Button>
                            <Button
                              type="button"
                              size="sm"
                              variant={row.is_active ? 'outline' : 'default'}
                              disabled={
                                (row.is_active && isSelf) ||
                                toggleStatusMutation.isPending
                              }
                              onClick={() => setPendingToggleUser(row)}
                            >
                              <Power className="h-3.5 w-3.5" />
                              {row.is_active
                                ? t('staffTeachers.actions.deactivate')
                                : t('staffTeachers.actions.activate')}
                            </Button>
                          </div>
                        </TableCell>
                      </TableRow>
                    )
                  })}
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

      <PersonnelFormDialog
        open={formOpen}
        onOpenChange={setFormOpen}
        kind={kind}
        editingUser={editingUser}
        departments={departments}
      />

      <PersonnelDetailDialog
        userId={detailUserId}
        onClose={() => setDetailUserId(null)}
        departments={departments}
      />

      <ConfirmationDialog
        open={pendingToggleUser !== null}
        onOpenChange={(open) => {
          if (!open && !toggleStatusMutation.isPending) {
            setPendingToggleUser(null)
          }
        }}
        title={
          pendingToggleUser?.is_active
            ? t('staffTeachers.confirm.deactivateTitle')
            : t('staffTeachers.confirm.activateTitle')
        }
        description={
          pendingToggleUser?.is_active
            ? t('staffTeachers.confirm.deactivateDesc', {
                loginId: pendingToggleUser.login_id,
              })
            : t('staffTeachers.confirm.activateDesc', {
                loginId: pendingToggleUser?.login_id ?? '',
              })
        }
        confirmLabel={
          pendingToggleUser?.is_active
            ? t('staffTeachers.actions.deactivate')
            : t('staffTeachers.actions.activate')
        }
        cancelLabel={t('common.cancel')}
        onConfirm={() => {
          if (pendingToggleUser) toggleStatusMutation.mutate(pendingToggleUser)
        }}
        isPending={toggleStatusMutation.isPending}
        variant={pendingToggleUser?.is_active ? 'destructive' : 'default'}
      />
    </div>
  )
}
