import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { AlertCircle, Building2, Plus, Trash2 } from 'lucide-react'
import { ApiError } from '@/api/client'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogTitle,
} from '@/components/ui/dialog'
import {
  assignMembership,
  getUser,
  listMemberships,
  removeMembership,
  type DepartmentItem,
  type DepartmentMembershipItem,
} from '@/features/staffTeachers/api/staffTeachersApi'
import { ConfirmationDialog } from '@/features/students/components/ConfirmationDialog'

interface PersonnelDetailDialogProps {
  userId: string | null
  onClose: () => void
  departments: DepartmentItem[]
}

export function PersonnelDetailDialog({
  userId,
  onClose,
  departments,
}: PersonnelDetailDialogProps) {
  const { t } = useTranslation()
  const queryClient = useQueryClient()
  const [selectedDeptId, setSelectedDeptId] = useState('')
  const [actionError, setActionError] = useState<string | null>(null)
  const [pendingRemove, setPendingRemove] =
    useState<DepartmentMembershipItem | null>(null)

  const userQuery = useQuery({
    queryKey: ['personnel', 'detail', userId],
    queryFn: () => getUser(userId as string),
    enabled: userId !== null,
  })

  const membershipsQuery = useQuery({
    queryKey: ['personnel', 'memberships', userId],
    queryFn: () =>
      listMemberships({
        user: userId as string,
        is_active: 'true',
        page_size: 100,
      }),
    enabled: userId !== null,
  })

  const assignMutation = useMutation({
    mutationFn: assignMembership,
    onSuccess: () => {
      setSelectedDeptId('')
      setActionError(null)
      void queryClient.invalidateQueries({ queryKey: ['personnel'] })
    },
    onError: (err) => {
      setActionError(
        err instanceof ApiError ? err.message : t('staffTeachers.errors.unexpected'),
      )
    },
  })

  const removeMutation = useMutation({
    mutationFn: removeMembership,
    onSuccess: () => {
      setPendingRemove(null)
      setActionError(null)
      void queryClient.invalidateQueries({ queryKey: ['personnel'] })
    },
    onError: (err) => {
      setPendingRemove(null)
      setActionError(
        err instanceof ApiError ? err.message : t('staffTeachers.errors.unexpected'),
      )
    },
  })

  const activeMemberships = membershipsQuery.data?.results ?? []
  const assignedDeptIds = new Set(activeMemberships.map((m) => m.department))
  const availableDepts = departments.filter(
    (d) => d.is_active && !assignedDeptIds.has(d.id),
  )

  const user = userQuery.data

  return (
    <>
      <Dialog
        open={userId !== null}
        onOpenChange={(open) => {
          if (!open) {
            setActionError(null)
            setSelectedDeptId('')
            onClose()
          }
        }}
      >
        <DialogContent>
          <div className="space-y-4">
            <div>
              <DialogTitle>{t('staffTeachers.detail.title')}</DialogTitle>
              <DialogDescription>
                {user ? user.login_id : t('staffTeachers.detail.loading')}
              </DialogDescription>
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

            {userQuery.isError && (
              <p className="text-sm text-destructive">
                {userQuery.error instanceof ApiError
                  ? userQuery.error.message
                  : t('staffTeachers.errors.unexpected')}
              </p>
            )}

            {user && (
              <div className="space-y-2 rounded-md border border-border bg-muted/30 p-3 text-sm">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">
                    {t('staffTeachers.detail.fullName')}
                  </span>
                  <span className="font-medium">
                    {[user.first_name, user.last_name].filter(Boolean).join(' ') ||
                      '—'}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">
                    {t('students.fields.email')}
                  </span>
                  <span>{user.email ?? '—'}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">
                    {t('staffTeachers.webRoleLabel')}
                  </span>
                  <Badge variant="default">{user.web_role ?? '—'}</Badge>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">
                    {t('staffTeachers.table.status')}
                  </span>
                  <Badge variant={user.is_active ? 'success' : 'muted'}>
                    {user.is_active
                      ? t('staffTeachers.status.active')
                      : t('staffTeachers.status.inactive')}
                  </Badge>
                </div>
              </div>
            )}

            <div className="space-y-2">
              <div className="flex items-center gap-1.5 text-sm font-medium">
                <Building2 className="h-4 w-4 text-primary" />
                <span>{t('dashboard.departments')}</span>
              </div>

              {activeMemberships.length > 0 ? (
                <div className="space-y-1.5">
                  {activeMemberships.map((m) => (
                    <div
                      key={m.id}
                      className="flex items-center justify-between rounded-md border border-border px-3 py-1.5 text-xs"
                    >
                      <span>
                        <strong className="font-mono">{m.department_code}</strong> —{' '}
                        {m.department_name}
                      </span>
                      <Button
                        type="button"
                        size="sm"
                        variant="ghost"
                        aria-label={t('staffTeachers.detail.removeDept')}
                        onClick={() => setPendingRemove(m)}
                        disabled={removeMutation.isPending}
                      >
                        <Trash2 className="h-3.5 w-3.5 text-destructive" />
                      </Button>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-muted-foreground">
                  {t('dashboard.noDepartments')}
                </p>
              )}

              {userId && availableDepts.length > 0 && (
                <div className="flex gap-2 pt-2">
                  <select
                    aria-label={t('staffTeachers.detail.selectDept')}
                    value={selectedDeptId}
                    onChange={(e) => setSelectedDeptId(e.target.value)}
                    className="flex h-9 w-full rounded-md border border-[var(--border)] bg-[var(--card)] px-2.5 text-xs"
                  >
                    <option value="">
                      {t('staffTeachers.detail.selectDeptPlaceholder')}
                    </option>
                    {availableDepts.map((dept) => (
                      <option key={dept.id} value={dept.id}>
                        {dept.code} — {dept.name}
                      </option>
                    ))}
                  </select>
                  <Button
                    type="button"
                    size="sm"
                    disabled={!selectedDeptId || assignMutation.isPending}
                    onClick={() => {
                      if (!selectedDeptId) return
                      assignMutation.mutate({
                        user: userId,
                        department: selectedDeptId,
                      })
                    }}
                  >
                    <Plus className="h-3.5 w-3.5" />
                    {t('staffTeachers.detail.assignDept')}
                  </Button>
                </div>
              )}
            </div>

            <div className="flex justify-end">
              <Button type="button" variant="outline" onClick={onClose}>
                {t('students.codeDialog.done')}
              </Button>
            </div>
          </div>
        </DialogContent>
      </Dialog>

      <ConfirmationDialog
        open={pendingRemove !== null}
        onOpenChange={(open) => {
          if (!open && !removeMutation.isPending) setPendingRemove(null)
        }}
        title={t('staffTeachers.detail.confirmRemoveTitle')}
        description={t('staffTeachers.detail.confirmRemoveDesc', {
          code: pendingRemove?.department_code ?? '',
        })}
        confirmLabel={t('staffTeachers.detail.confirmRemoveAction')}
        cancelLabel={t('common.cancel')}
        onConfirm={() => {
          if (pendingRemove) removeMutation.mutate(pendingRemove.id)
        }}
        isPending={removeMutation.isPending}
        variant="destructive"
      />
    </>
  )
}
