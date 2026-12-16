import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import {
  AlertCircle,
  Archive,
  CheckCircle2,
  Eye,
  Megaphone,
  Pencil,
  Send,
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
import { listAcademicGroups } from '@/features/academics/api/academicsApi'
import {
  archiveAnnouncement,
  deleteAnnouncement,
  listManagedAnnouncements,
  listMyAnnouncements,
  publishAnnouncement,
  type AnnouncementStatus,
  type ManagedAnnouncementItem,
} from '@/features/announcements/api/announcementsApi'
import { AnnouncementDetailDialog } from '@/features/announcements/components/AnnouncementDetailDialog'
import { AnnouncementFormDialog } from '@/features/announcements/components/AnnouncementFormDialog'
import { useAuth } from '@/features/auth/hooks/useAuth'
import {
  listDepartments,
  type DepartmentItem,
} from '@/features/departments/api/departmentsApi'
import { ConfirmationDialog } from '@/features/students/components/ConfirmationDialog'

type AnnouncementAction =
  | { kind: 'publish'; item: ManagedAnnouncementItem }
  | { kind: 'archive'; item: ManagedAnnouncementItem }
  | { kind: 'delete'; item: ManagedAnnouncementItem }

export function AnnouncementsPage() {
  const { t } = useTranslation()
  const { user, role } = useAuth()
  const queryClient = useQueryClient()

  const [tab, setTab] = useState<'manage' | 'feed'>('manage')
  const [statusFilter, setStatusFilter] = useState<AnnouncementStatus | ''>('')
  const [deptFilter, setDeptFilter] = useState('')
  const [page, setPage] = useState(1)

  const [formOpen, setFormOpen] = useState(false)
  const [editingAnnouncement, setEditingAnnouncement] =
    useState<ManagedAnnouncementItem | null>(null)
  const [viewingAnnouncement, setViewingAnnouncement] =
    useState<ManagedAnnouncementItem | null>(null)
  const [pendingAction, setPendingAction] =
    useState<AnnouncementAction | null>(null)
  const [successMsg, setSuccessMsg] = useState<string | null>(null)
  const [actionError, setActionError] = useState<string | null>(null)

  const managedQuery = useQuery({
    queryKey: ['announcements', 'manage', statusFilter, deptFilter, page],
    queryFn: () =>
      listManagedAnnouncements({
        status: statusFilter || undefined,
        department: deptFilter || undefined,
        page,
        page_size: 20,
      }),
    enabled: tab === 'manage',
  })

  const feedQuery = useQuery({
    queryKey: ['announcements', 'feed'],
    queryFn: () => listMyAnnouncements({ page_size: 20 }),
    enabled: tab === 'feed',
  })

  const departmentsQuery = useQuery({
    queryKey: ['announcements', 'departments'],
    queryFn: () => listDepartments({ is_active: 'true', page_size: 100 }),
    enabled: role === 'admin',
  })

  const groupsQuery = useQuery({
    queryKey: ['announcements', 'groups'],
    queryFn: () => listAcademicGroups({ page_size: 100 }),
    enabled: role === 'admin',
  })

  const availableDepartments: DepartmentItem[] =
    role === 'admin' && departmentsQuery.data?.results.length
      ? departmentsQuery.data.results
      : (user?.memberships ?? []).map((m) => ({
          id: m.department_id,
          code: m.department_code,
          name: m.department_name,
          is_active: true,
          created_at: '',
          updated_at: '',
        }))

  const groups = (groupsQuery.data?.results ?? []).filter((g) => g.is_active)

  const notifySaved = (msgKey: string) => {
    setActionError(null)
    setSuccessMsg(t(msgKey))
  }

  const actionMutation = useMutation({
    mutationFn: async (action: AnnouncementAction) => {
      if (action.kind === 'publish') return publishAnnouncement(action.item.id)
      if (action.kind === 'archive') return archiveAnnouncement(action.item.id)
      return deleteAnnouncement(action.item.id)
    },
    onSuccess: (_data, variables) => {
      setPendingAction(null)
      notifySaved(
        variables.kind === 'publish'
          ? 'announcements.messages.published'
          : variables.kind === 'archive'
            ? 'announcements.messages.archived'
            : 'announcements.messages.deleted',
      )
      void queryClient.invalidateQueries({ queryKey: ['announcements'] })
    },
    onError: (err) => {
      setPendingAction(null)
      setActionError(
        err instanceof ApiError ? err.message : t('announcements.errors.unexpected'),
      )
    },
  })

  const managed = managedQuery.data?.results ?? []
  const hasNext = Boolean(managedQuery.data?.next)
  const hasPrevious = Boolean(managedQuery.data?.previous)

  const getQueryError = (err: unknown): string => {
    if (err instanceof ApiError) {
      if (err.status === 401) return t('auth.sessionExpired')
      if (err.status === 403) return t('announcements.errors.forbidden')
      return err.message
    }
    return t('announcements.errors.unexpected')
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-foreground">
            {t('announcements.title')}
          </h1>
          <p className="text-sm text-muted-foreground">
            {t('announcements.subtitle')}
          </p>
        </div>

        <Button
          type="button"
          onClick={() => {
            setEditingAnnouncement(null)
            setFormOpen(true)
          }}
        >
          <Megaphone className="h-4 w-4" />
          {t('announcements.form.createTitle')}
        </Button>
      </div>

      {successMsg && (
        <div
          role="status"
          className="flex items-center gap-2 rounded-md border border-emerald-500/40 bg-emerald-500/10 p-3 text-sm text-emerald-700 dark:text-emerald-300"
        >
          <CheckCircle2 className="h-4 w-4 shrink-0" />
          <span>{successMsg}</span>
        </div>
      )}

      {actionError && (
        <div
          role="alert"
          className="flex items-start gap-2 rounded-md border border-destructive/40 bg-destructive/10 p-3 text-sm text-destructive"
        >
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
          <span>{actionError}</span>
        </div>
      )}

      <div className="flex gap-2 border-b border-border pb-2">
        <Button
          type="button"
          size="sm"
          variant={tab === 'manage' ? 'default' : 'outline'}
          onClick={() => setTab('manage')}
        >
          {t('announcements.tabs.manage')}
        </Button>
        <Button
          type="button"
          size="sm"
          variant={tab === 'feed' ? 'default' : 'outline'}
          onClick={() => setTab('feed')}
        >
          {t('announcements.tabs.feed')}
        </Button>
      </div>

      {tab === 'manage' && (
        <Card>
          <CardHeader>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <CardTitle>{t('announcements.tabs.manage')}</CardTitle>
                <CardDescription>
                  {t('announcements.manageSubtitle')}
                </CardDescription>
              </div>
              <Badge variant="success">{t('dashboard.apiReady')}</Badge>
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid gap-3 sm:grid-cols-2">
              <select
                aria-label={t('staffTeachers.filters.status')}
                value={statusFilter}
                onChange={(e) => {
                  setStatusFilter(e.target.value as AnnouncementStatus | '')
                  setPage(1)
                }}
                className="flex h-10 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
              >
                <option value="">{t('staffTeachers.filters.allStatuses')}</option>
                <option value="draft">{t('announcements.status.draft')}</option>
                <option value="published">
                  {t('announcements.status.published')}
                </option>
                <option value="archived">
                  {t('announcements.status.archived')}
                </option>
              </select>

              <select
                aria-label={t('announcements.fields.department')}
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
                {availableDepartments.map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.code} — {d.name}
                  </option>
                ))}
              </select>
            </div>

            {managedQuery.isLoading ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('announcements.messages.loading')}
              </p>
            ) : managedQuery.isError ? (
              <div
                role="alert"
                className="flex items-start gap-2 rounded-md border border-destructive/40 bg-destructive/10 p-4 text-sm text-destructive"
              >
                <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
                <span>{getQueryError(managedQuery.error)}</span>
              </div>
            ) : managed.length === 0 ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('announcements.messages.empty')}
              </p>
            ) : (
              <div className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>{t('announcements.fields.title')}</TableHead>
                      <TableHead>{t('announcements.fields.department')}</TableHead>
                      <TableHead>{t('staffTeachers.table.status')}</TableHead>
                      <TableHead className="text-right">
                        {t('staffTeachers.table.actions')}
                      </TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {managed.map((ann) => (
                      <TableRow key={ann.id}>
                        <TableCell>
                          <div className="font-medium">{ann.title}</div>
                          <div className="text-xs text-muted-foreground">
                            {ann.author_name}
                          </div>
                        </TableCell>
                        <TableCell className="font-mono text-xs">
                          {ann.department_code}
                        </TableCell>
                        <TableCell>
                          <Badge
                            variant={
                              ann.status === 'published'
                                ? 'success'
                                : ann.status === 'draft'
                                  ? 'warning'
                                  : 'muted'
                            }
                          >
                            {t(`announcements.status.${ann.status}`)}
                          </Badge>
                        </TableCell>
                        <TableCell className="text-right">
                          <div className="flex justify-end gap-1.5">
                            <Button
                              type="button"
                              size="sm"
                              variant="outline"
                              aria-label={`${t('staffTeachers.actions.details')} ${ann.title}`}
                              onClick={() => setViewingAnnouncement(ann)}
                            >
                              <Eye className="h-3.5 w-3.5" />
                            </Button>
                            {ann.status === 'draft' && (
                              <>
                                <Button
                                  type="button"
                                  size="sm"
                                  variant="outline"
                                  aria-label={`${t('staffTeachers.actions.edit')} ${ann.title}`}
                                  onClick={() => {
                                    setEditingAnnouncement(ann)
                                    setFormOpen(true)
                                  }}
                                >
                                  <Pencil className="h-3.5 w-3.5" />
                                </Button>
                                <Button
                                  type="button"
                                  size="sm"
                                  variant="default"
                                  aria-label={`${t('announcements.actions.publish')} ${ann.title}`}
                                  onClick={() =>
                                    setPendingAction({
                                      kind: 'publish',
                                      item: ann,
                                    })
                                  }
                                >
                                  <Send className="h-3.5 w-3.5" />
                                  {t('announcements.actions.publish')}
                                </Button>
                                <Button
                                  type="button"
                                  size="sm"
                                  variant="ghost"
                                  aria-label={`${t('departments.members.remove')} ${ann.title}`}
                                  onClick={() =>
                                    setPendingAction({
                                      kind: 'delete',
                                      item: ann,
                                    })
                                  }
                                >
                                  <Trash2 className="h-3.5 w-3.5 text-destructive" />
                                </Button>
                              </>
                            )}
                            {ann.status === 'published' && (
                              <Button
                                type="button"
                                size="sm"
                                variant="outline"
                                aria-label={`${t('announcements.actions.archive')} ${ann.title}`}
                                onClick={() =>
                                  setPendingAction({
                                    kind: 'archive',
                                    item: ann,
                                  })
                                }
                              >
                                <Archive className="h-3.5 w-3.5" />
                                {t('announcements.actions.archive')}
                              </Button>
                            )}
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
      )}

      {tab === 'feed' && (
        <Card>
          <CardHeader>
            <CardTitle>{t('announcements.tabs.feed')}</CardTitle>
            <CardDescription>{t('announcements.feedSubtitle')}</CardDescription>
          </CardHeader>
          <CardContent>
            {feedQuery.isLoading ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('announcements.messages.loading')}
              </p>
            ) : feedQuery.isError ? (
              <div
                role="alert"
                className="flex items-start gap-2 rounded-md border border-amber-500/40 bg-amber-500/10 p-4 text-sm text-amber-800 dark:text-amber-300"
              >
                <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
                <span>
                  {feedQuery.error instanceof ApiError &&
                  feedQuery.error.status === 403
                    ? t('announcements.errors.studentOnlyFeed')
                    : getQueryError(feedQuery.error)}
                </span>
              </div>
            ) : (feedQuery.data?.results.length ?? 0) === 0 ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('announcements.messages.empty')}
              </p>
            ) : (
              <div className="space-y-3">
                {feedQuery.data?.results.map((item) => (
                  <div
                    key={item.id}
                    className="space-y-1 rounded-md border border-border p-4"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <h4 className="font-semibold">{item.title}</h4>
                      <Badge variant="muted">{item.department_code}</Badge>
                    </div>
                    <p className="text-sm text-muted-foreground">
                      {item.content}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      )}

      <AnnouncementFormDialog
        open={formOpen}
        onOpenChange={setFormOpen}
        editingAnnouncement={editingAnnouncement}
        departments={availableDepartments}
        groups={groups}
        onSaved={() => notifySaved('announcements.messages.saved')}
      />

      <AnnouncementDetailDialog
        announcement={viewingAnnouncement}
        onClose={() => setViewingAnnouncement(null)}
      />

      <ConfirmationDialog
        open={pendingAction !== null}
        onOpenChange={(open) => {
          if (!open && !actionMutation.isPending) setPendingAction(null)
        }}
        title={
          pendingAction?.kind === 'publish'
            ? t('announcements.confirm.publishTitle')
            : pendingAction?.kind === 'archive'
              ? t('announcements.confirm.archiveTitle')
              : t('announcements.confirm.deleteTitle')
        }
        description={
          pendingAction?.kind === 'publish'
            ? t('announcements.confirm.publishDesc', {
                title: pendingAction.item.title,
              })
            : pendingAction?.kind === 'archive'
              ? t('announcements.confirm.archiveDesc', {
                  title: pendingAction.item.title,
                })
              : t('announcements.confirm.deleteDesc', {
                  title: pendingAction?.item.title ?? '',
                })
        }
        confirmLabel={
          pendingAction?.kind === 'publish'
            ? t('announcements.actions.publish')
            : pendingAction?.kind === 'archive'
              ? t('announcements.actions.archive')
              : t('departments.members.remove')
        }
        cancelLabel={t('common.cancel')}
        onConfirm={() => {
          if (pendingAction) actionMutation.mutate(pendingAction)
        }}
        isPending={actionMutation.isPending}
        variant={pendingAction?.kind === 'delete' ? 'destructive' : 'default'}
      />
    </div>
  )
}
