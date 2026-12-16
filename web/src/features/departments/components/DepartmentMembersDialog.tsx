import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { AlertCircle, Plus, Power, Trash2, Users } from 'lucide-react'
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
  getDepartment,
  listMemberships,
  removeMembership,
  updateMembership,
  type DepartmentMembershipItem,
} from '@/features/departments/api/departmentsApi'
import { listUsers } from '@/features/staffTeachers/api/staffTeachersApi'
import { ConfirmationDialog } from '@/features/students/components/ConfirmationDialog'

interface DepartmentMembersDialogProps {
  departmentId: string | null
  onClose: () => void
}

export function DepartmentMembersDialog({
  departmentId,
  onClose,
}: DepartmentMembersDialogProps) {
  const { t } = useTranslation()
  const queryClient = useQueryClient()
  const [selectedUserId, setSelectedUserId] = useState('')
  const [actionError, setActionError] = useState<string | null>(null)
  const [pendingRemove, setPendingRemove] =
    useState<DepartmentMembershipItem | null>(null)

  const deptQuery = useQuery({
    queryKey: ['departments', 'detail', departmentId],
    queryFn: () => getDepartment(departmentId as string),
    enabled: departmentId !== null,
  })

  const membershipsQuery = useQuery({
    queryKey: ['departments', 'memberships', departmentId],
    queryFn: () =>
      listMemberships({
        department: departmentId as string,
        page_size: 100,
      }),
    enabled: departmentId !== null,
  })

  const usersQuery = useQuery({
    queryKey: ['departments', 'assignable-users'],
    queryFn: () => listUsers({ is_active: 'true', page_size: 100 }),
    enabled: departmentId !== null,
  })

  const assignMutation = useMutation({
    mutationFn: assignMembership,
    onSuccess: () => {
      setSelectedUserId('')
      setActionError(null)
      void queryClient.invalidateQueries({ queryKey: ['departments'] })
      void queryClient.invalidateQueries({ queryKey: ['personnel'] })
    },
    onError: (err) => {
      setActionError(
        err instanceof ApiError ? err.message : t('departments.errors.unexpected'),
      )
    },
  })

  const toggleMutation = useMutation({
    mutationFn: ({ id, is_active }: { id: string; is_active: boolean }) =>
      updateMembership(id, { is_active }),
    onSuccess: () => {
      setActionError(null)
      void queryClient.invalidateQueries({ queryKey: ['departments'] })
      void queryClient.invalidateQueries({ queryKey: ['personnel'] })
    },
    onError: (err) => {
      setActionError(
        err instanceof ApiError ? err.message : t('departments.errors.unexpected'),
      )
    },
  })

  const removeMutation = useMutation({
    mutationFn: removeMembership,
    onSuccess: () => {
      setPendingRemove(null)
      setActionError(null)
      void queryClient.invalidateQueries({ queryKey: ['departments'] })
      void queryClient.invalidateQueries({ queryKey: ['personnel'] })
    },
    onError: (err) => {
      setPendingRemove(null)
      setActionError(
        err instanceof ApiError ? err.message : t('departments.errors.unexpected'),
      )
    },
  })

  const memberships = membershipsQuery.data?.results ?? []
  const activeUserIds = new Set(
    memberships.filter((m) => m.is_active).map((m) => m.user),
  )
  const assignableUsers = (usersQuery.data?.results ?? []).filter(
    (u) => u.user_type !== 'student' && !activeUserIds.has(u.id),
  )

  const dept = deptQuery.data

  return (
    <>
      <Dialog
        open={departmentId !== null}
        onOpenChange={(open) => {
          if (!open) {
            setActionError(null)
            setSelectedUserId('')
            onClose()
          }
        }}
      >
        <DialogContent>
          <div className="space-y-4">
            <div>
              <DialogTitle>{t('departments.members.title')}</DialogTitle>
              <DialogDescription>
                {dept
                  ? `${dept.code} — ${dept.name}`
                  : t('departments.members.loading')}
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

            <div className="space-y-2">
              <div className="flex items-center gap-1.5 text-sm font-medium">
                <Users className="h-4 w-4 text-primary" />
                <span>{t('departments.members.listLabel')}</span>
              </div>

              {membershipsQuery.isLoading ? (
                <p className="text-xs text-muted-foreground">
                  {t('departments.members.loading')}
                </p>
              ) : memberships.length === 0 ? (
                <p className="text-xs text-muted-foreground">
                  {t('departments.members.empty')}
                </p>
              ) : (
                <div className="max-h-56 space-y-1.5 overflow-y-auto">
                  {memberships.map((m) => (
                    <div
                      key={m.id}
                      className="flex items-center justify-between gap-2 rounded-md border border-border px-3 py-1.5 text-xs"
                    >
                      <div className="flex items-center gap-2">
                        <span className="font-mono font-medium">
                          {m.user_login_id}
                        </span>
                        <Badge variant={m.is_active ? 'success' : 'muted'}>
                          {m.is_active
                            ? t('staffTeachers.status.active')
                            : t('staffTeachers.status.inactive')}
                        </Badge>
                      </div>
                      <div className="flex items-center gap-1">
                        <Button
                          type="button"
                          size="sm"
                          variant="ghost"
                          aria-label={`${t('departments.members.toggle')} ${m.user_login_id}`}
                          onClick={() =>
                            toggleMutation.mutate({
                              id: m.id,
                              is_active: !m.is_active,
                            })
                          }
                          disabled={toggleMutation.isPending}
                        >
                          <Power className="h-3.5 w-3.5" />
                        </Button>
                        {m.is_active && (
                          <Button
                            type="button"
                            size="sm"
                            variant="ghost"
                            aria-label={`${t('departments.members.remove')} ${m.user_login_id}`}
                            onClick={() => setPendingRemove(m)}
                            disabled={removeMutation.isPending}
                          >
                            <Trash2 className="h-3.5 w-3.5 text-destructive" />
                          </Button>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {departmentId && assignableUsers.length > 0 && (
                <div className="flex gap-2 pt-2">
                  <select
                    aria-label={t('departments.members.selectUser')}
                    value={selectedUserId}
                    onChange={(e) => setSelectedUserId(e.target.value)}
                    className="flex h-9 w-full rounded-md border border-[var(--border)] bg-[var(--card)] px-2.5 text-xs"
                  >
                    <option value="">
                      {t('departments.members.selectUserPlaceholder')}
                    </option>
                    {assignableUsers.map((u) => (
                      <option key={u.id} value={u.id}>
                        {u.login_id} ({u.user_type})
                      </option>
                    ))}
                  </select>
                  <Button
                    type="button"
                    size="sm"
                    disabled={!selectedUserId || assignMutation.isPending}
                    onClick={() => {
                      if (!selectedUserId) return
                      assignMutation.mutate({
                        user: selectedUserId,
                        department: departmentId,
                      })
                    }}
                  >
                    <Plus className="h-3.5 w-3.5" />
                    {t('departments.members.assign')}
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
        title={t('departments.members.confirmRemoveTitle')}
        description={t('departments.members.confirmRemoveDesc', {
          loginId: pendingRemove?.user_login_id ?? '',
        })}
        confirmLabel={t('departments.members.remove')}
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
