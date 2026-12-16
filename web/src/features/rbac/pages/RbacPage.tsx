import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import {
  AlertCircle,
  KeyRound,
  Pencil,
  Plus,
  ShieldCheck,
  Trash2,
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
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import { listDepartments } from '@/features/departments/api/departmentsApi'
import {
  assignRole,
  getUserEffectivePermissions,
  listPermissions,
  listRoleAssignments,
  listRoles,
  revokeRoleAssignment,
  type RoleAssignmentItem,
  type RoleItem,
} from '@/features/rbac/api/rbacApi'
import { RoleFormDialog } from '@/features/rbac/components/RoleFormDialog'
import { listUsers } from '@/features/staffTeachers/api/staffTeachersApi'
import { ConfirmationDialog } from '@/features/students/components/ConfirmationDialog'

export function RbacPage() {
  const { t } = useTranslation()
  const queryClient = useQueryClient()

  const [roleDialogOpen, setRoleDialogOpen] = useState(false)
  const [editingRole, setEditingRole] = useState<RoleItem | null>(null)

  const [assignUserId, setAssignUserId] = useState('')
  const [assignRoleId, setAssignRoleId] = useState('')
  const [assignDeptId, setAssignDeptId] = useState('')
  const [assignError, setAssignError] = useState<string | null>(null)
  const [pendingRevoke, setPendingRevoke] =
    useState<RoleAssignmentItem | null>(null)

  const [inspectUserId, setInspectUserId] = useState('')
  const [inspectDeptCode, setInspectDeptCode] = useState('')

  const permissionsQuery = useQuery({
    queryKey: ['rbac', 'permissions'],
    queryFn: listPermissions,
  })

  const rolesQuery = useQuery({
    queryKey: ['rbac', 'roles'],
    queryFn: () => listRoles({ page_size: 100 }),
  })

  const assignmentsQuery = useQuery({
    queryKey: ['rbac', 'assignments'],
    queryFn: () => listRoleAssignments({ is_active: 'true', page_size: 100 }),
  })

  const usersQuery = useQuery({
    queryKey: ['rbac', 'users'],
    queryFn: () => listUsers({ is_active: 'true', page_size: 100 }),
  })

  const departmentsQuery = useQuery({
    queryKey: ['rbac', 'departments'],
    queryFn: () => listDepartments({ is_active: 'true', page_size: 100 }),
  })

  const effectivePermsQuery = useQuery({
    queryKey: ['rbac', 'effective', inspectUserId, inspectDeptCode],
    queryFn: () =>
      getUserEffectivePermissions(
        inspectUserId,
        inspectDeptCode || undefined,
      ),
    enabled: Boolean(inspectUserId),
  })

  const assignMutation = useMutation({
    mutationFn: assignRole,
    onSuccess: () => {
      setAssignError(null)
      setAssignUserId('')
      setAssignRoleId('')
      setAssignDeptId('')
      void queryClient.invalidateQueries({ queryKey: ['rbac'] })
    },
    onError: (err) => {
      setAssignError(
        err instanceof ApiError ? err.message : t('rbac.errors.unexpected'),
      )
    },
  })

  const revokeMutation = useMutation({
    mutationFn: revokeRoleAssignment,
    onSuccess: () => {
      setPendingRevoke(null)
      setAssignError(null)
      void queryClient.invalidateQueries({ queryKey: ['rbac'] })
    },
    onError: (err) => {
      setPendingRevoke(null)
      setAssignError(
        err instanceof ApiError ? err.message : t('rbac.errors.unexpected'),
      )
    },
  })

  const permissions = permissionsQuery.data ?? []
  const roles = rolesQuery.data?.results ?? []
  const assignments = assignmentsQuery.data?.results ?? []
  const departments = departmentsQuery.data?.results ?? []
  const assignableUsers = (usersQuery.data?.results ?? []).filter(
    (u) => u.user_type !== 'student',
  )

  const getQueryErrorMessage = (err: unknown): string => {
    if (err instanceof ApiError) {
      if (err.status === 401) return t('auth.sessionExpired')
      if (err.status === 403) return t('rbac.errors.forbidden')
      return err.message
    }
    return t('rbac.errors.unexpected')
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-foreground">
            {t('rbac.title')}
          </h1>
          <p className="text-sm text-muted-foreground">{t('rbac.subtitle')}</p>
        </div>

        <Button
          type="button"
          onClick={() => {
            setEditingRole(null)
            setRoleDialogOpen(true)
          }}
        >
          <ShieldCheck className="h-4 w-4" />
          {t('rbac.actions.createRole')}
        </Button>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <div className="flex items-center justify-between gap-2">
              <div>
                <CardTitle>{t('rbac.roles.title')}</CardTitle>
                <CardDescription>{t('rbac.roles.subtitle')}</CardDescription>
              </div>
              <Badge variant="success">{t('dashboard.apiReady')}</Badge>
            </div>
          </CardHeader>
          <CardContent>
            {rolesQuery.isLoading ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('rbac.roles.loading')}
              </p>
            ) : rolesQuery.isError ? (
              <div
                role="alert"
                className="flex items-start gap-2 rounded-md border border-destructive/40 bg-destructive/10 p-3 text-sm text-destructive"
              >
                <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
                <span>{getQueryErrorMessage(rolesQuery.error)}</span>
              </div>
            ) : roles.length === 0 ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('rbac.roles.empty')}
              </p>
            ) : (
              <div className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>{t('rbac.fields.code')}</TableHead>
                      <TableHead>{t('rbac.fields.scope')}</TableHead>
                      <TableHead>{t('rbac.fields.permissions')}</TableHead>
                      <TableHead className="text-right">
                        {t('staffTeachers.table.actions')}
                      </TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {roles.map((role) => (
                      <TableRow key={role.id}>
                        <TableCell>
                          <div className="font-mono font-semibold">
                            {role.code}
                          </div>
                          <div className="text-xs text-muted-foreground">
                            {role.name}
                          </div>
                        </TableCell>
                        <TableCell>
                          <Badge variant="muted">{role.scope}</Badge>
                        </TableCell>
                        <TableCell>
                          <div className="flex flex-wrap gap-1">
                            {role.permission_codes.length > 0 ? (
                              role.permission_codes.map((code) => (
                                <Badge key={code} variant="default">
                                  {code}
                                </Badge>
                              ))
                            ) : (
                              <span className="text-xs text-muted-foreground">
                                —
                              </span>
                            )}
                          </div>
                        </TableCell>
                        <TableCell className="text-right">
                          <Button
                            type="button"
                            size="sm"
                            variant="outline"
                            aria-label={`${t('staffTeachers.actions.edit')} ${role.code}`}
                            onClick={() => {
                              setEditingRole(role)
                              setRoleDialogOpen(true)
                            }}
                          >
                            <Pencil className="h-3.5 w-3.5" />
                            {t('staffTeachers.actions.edit')}
                          </Button>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <div className="flex items-center gap-2">
              <KeyRound className="h-4 w-4 text-primary" />
              <CardTitle>{t('rbac.permissions.title')}</CardTitle>
            </div>
            <CardDescription>{t('rbac.permissions.subtitle')}</CardDescription>
          </CardHeader>
          <CardContent>
            {permissionsQuery.isLoading ? (
              <p className="text-xs text-muted-foreground">
                {t('rbac.permissions.loading')}
              </p>
            ) : permissions.length === 0 ? (
              <p className="text-xs text-muted-foreground">
                {t('rbac.permissions.empty')}
              </p>
            ) : (
              <div className="space-y-2">
                {permissions.map((perm) => (
                  <div
                    key={perm.id}
                    className="rounded-md border border-border p-2.5 text-xs"
                  >
                    <div className="font-mono font-semibold">{perm.code}</div>
                    <div className="text-muted-foreground">{perm.name}</div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>{t('rbac.assignments.title')}</CardTitle>
            <CardDescription>{t('rbac.assignments.subtitle')}</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {assignError && (
              <div
                role="alert"
                className="flex items-start gap-2 rounded-md border border-destructive/40 bg-destructive/10 p-3 text-sm text-destructive"
              >
                <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
                <span>{assignError}</span>
              </div>
            )}

            <div className="grid gap-2 sm:grid-cols-3">
              <select
                aria-label={t('rbac.assignments.selectUser')}
                value={assignUserId}
                onChange={(e) => setAssignUserId(e.target.value)}
                className="flex h-9 w-full rounded-md border border-[var(--border)] bg-[var(--card)] px-2.5 text-xs"
              >
                <option value="">
                  {t('rbac.assignments.selectUserPlaceholder')}
                </option>
                {assignableUsers.map((u) => (
                  <option key={u.id} value={u.id}>
                    {u.login_id}
                  </option>
                ))}
              </select>

              <select
                aria-label={t('rbac.assignments.selectRole')}
                value={assignRoleId}
                onChange={(e) => setAssignRoleId(e.target.value)}
                className="flex h-9 w-full rounded-md border border-[var(--border)] bg-[var(--card)] px-2.5 text-xs"
              >
                <option value="">
                  {t('rbac.assignments.selectRolePlaceholder')}
                </option>
                {roles
                  .filter((r) => r.is_active)
                  .map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.code} ({r.scope})
                    </option>
                  ))}
              </select>

              <select
                aria-label={t('rbac.assignments.selectDepartment')}
                value={assignDeptId}
                onChange={(e) => setAssignDeptId(e.target.value)}
                className="flex h-9 w-full rounded-md border border-[var(--border)] bg-[var(--card)] px-2.5 text-xs"
              >
                <option value="">
                  {t('rbac.assignments.globalScopeOption')}
                </option>
                {departments.map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.code} — {d.name}
                  </option>
                ))}
              </select>
            </div>

            <Button
              type="button"
              size="sm"
              disabled={!assignUserId || !assignRoleId || assignMutation.isPending}
              onClick={() =>
                assignMutation.mutate({
                  user: assignUserId,
                  role: assignRoleId,
                  department: assignDeptId || null,
                })
              }
            >
              <Plus className="h-3.5 w-3.5" />
              {t('rbac.assignments.assignAction')}
            </Button>

            {assignments.length === 0 ? (
              <p className="text-xs text-muted-foreground">
                {t('rbac.assignments.empty')}
              </p>
            ) : (
              <div className="space-y-1.5">
                {assignments.map((a) => (
                  <div
                    key={a.id}
                    className="flex items-center justify-between gap-2 rounded-md border border-border px-3 py-2 text-xs"
                  >
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="font-mono font-semibold">
                        {a.user_login_id}
                      </span>
                      <Badge variant="default">{a.role_code}</Badge>
                      <Badge variant="muted">
                        {a.department_code ?? 'GLOBAL'}
                      </Badge>
                    </div>
                    <Button
                      type="button"
                      size="sm"
                      variant="ghost"
                      aria-label={`${t('rbac.assignments.revoke')} ${a.user_login_id} ${a.role_code}`}
                      onClick={() => setPendingRevoke(a)}
                      disabled={revokeMutation.isPending}
                    >
                      <Trash2 className="h-3.5 w-3.5 text-destructive" />
                    </Button>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>{t('rbac.inspector.title')}</CardTitle>
            <CardDescription>{t('rbac.inspector.subtitle')}</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid gap-2 sm:grid-cols-2">
              <select
                aria-label={t('rbac.inspector.selectUser')}
                value={inspectUserId}
                onChange={(e) => setInspectUserId(e.target.value)}
                className="flex h-9 w-full rounded-md border border-[var(--border)] bg-[var(--card)] px-2.5 text-xs"
              >
                <option value="">
                  {t('rbac.inspector.selectUserPlaceholder')}
                </option>
                {assignableUsers.map((u) => (
                  <option key={u.id} value={u.id}>
                    {u.login_id} ({u.user_type})
                  </option>
                ))}
              </select>

              <select
                aria-label={t('rbac.inspector.selectDepartment')}
                value={inspectDeptCode}
                onChange={(e) => setInspectDeptCode(e.target.value)}
                className="flex h-9 w-full rounded-md border border-[var(--border)] bg-[var(--card)] px-2.5 text-xs"
              >
                <option value="">
                  {t('rbac.inspector.globalOnlyOption')}
                </option>
                {departments.map((d) => (
                  <option key={d.id} value={d.code}>
                    {d.code} — {d.name}
                  </option>
                ))}
              </select>
            </div>

            {!inspectUserId ? (
              <p className="text-xs text-muted-foreground">
                {t('rbac.inspector.prompt')}
              </p>
            ) : effectivePermsQuery.isLoading ? (
              <p className="text-xs text-muted-foreground">
                {t('rbac.inspector.loading')}
              </p>
            ) : effectivePermsQuery.isError ? (
              <p className="text-xs text-destructive">
                {getQueryErrorMessage(effectivePermsQuery.error)}
              </p>
            ) : (
              <div className="space-y-2">
                <div className="flex flex-wrap gap-1.5">
                  {effectivePermsQuery.data?.permissions.length ? (
                    effectivePermsQuery.data.permissions.map((code) => (
                      <Badge key={code} variant="success">
                        {code}
                      </Badge>
                    ))
                  ) : (
                    <p className="text-xs text-muted-foreground">
                      {t('rbac.inspector.empty')}
                    </p>
                  )}
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      <RoleFormDialog
        open={roleDialogOpen}
        onOpenChange={setRoleDialogOpen}
        editingRole={editingRole}
        permissions={permissions}
      />

      <ConfirmationDialog
        open={pendingRevoke !== null}
        onOpenChange={(open) => {
          if (!open && !revokeMutation.isPending) setPendingRevoke(null)
        }}
        title={t('rbac.assignments.confirmRevokeTitle')}
        description={t('rbac.assignments.confirmRevokeDesc', {
          roleCode: pendingRevoke?.role_code ?? '',
          loginId: pendingRevoke?.user_login_id ?? '',
        })}
        confirmLabel={t('rbac.assignments.revoke')}
        cancelLabel={t('common.cancel')}
        onConfirm={() => {
          if (pendingRevoke) revokeMutation.mutate(pendingRevoke.id)
        }}
        isPending={revokeMutation.isPending}
        variant="destructive"
      />
    </div>
  )
}
