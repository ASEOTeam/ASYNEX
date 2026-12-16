import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import {
  AlertCircle,
  CalendarDays,
  CheckCircle2,
  Clock,
  Pencil,
  Plus,
  Power,
  Search,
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
  listAcademicGroups,
  listCourseOfferings,
} from '@/features/academics/api/academicsApi'
import { listUsers } from '@/features/staffTeachers/api/staffTeachersApi'
import { ConfirmationDialog } from '@/features/students/components/ConfirmationDialog'
import {
  deleteLessonRule,
  listBellSchedules,
  listLessonRules,
  listRooms,
  updateRoom,
  type RoomItem,
  type WeeklyLessonRuleItem,
} from '@/features/timetable/api/timetableApi'
import { LessonRuleFormDialog } from '@/features/timetable/components/LessonRuleFormDialog'
import {
  BellScheduleFormDialog,
  RoomFormDialog,
} from '@/features/timetable/components/RoomAndScheduleDialogs'

type TimetableTab = 'weekly' | 'rules' | 'rooms' | 'schedules'

export function TimetableManagementPage() {
  const { t } = useTranslation()
  const queryClient = useQueryClient()

  const [activeTab, setActiveTab] = useState<TimetableTab>('weekly')
  const [roomSearch, setRoomSearch] = useState('')
  const [weekdayFilter, setWeekdayFilter] = useState('')
  const [roomFilter, setRoomFilter] = useState('')

  const [roomDialogOpen, setRoomDialogOpen] = useState(false)
  const [editingRoom, setEditingRoom] = useState<RoomItem | null>(null)
  const [scheduleDialogOpen, setScheduleDialogOpen] = useState(false)
  const [ruleDialogOpen, setRuleDialogOpen] = useState(false)
  const [editingRule, setEditingRule] = useState<WeeklyLessonRuleItem | null>(
    null,
  )

  const [pendingDeleteRule, setPendingDeleteRule] =
    useState<WeeklyLessonRuleItem | null>(null)
  const [pendingToggleRoom, setPendingToggleRoom] = useState<RoomItem | null>(
    null,
  )

  const [successMsg, setSuccessMsg] = useState<string | null>(null)
  const [actionError, setActionError] = useState<string | null>(null)

  const roomsQuery = useQuery({
    queryKey: ['timetable', 'rooms', roomSearch],
    queryFn: () =>
      listRooms({ search: roomSearch.trim() || undefined, page_size: 100 }),
  })

  const schedulesQuery = useQuery({
    queryKey: ['timetable', 'schedules'],
    queryFn: () => listBellSchedules({ page_size: 100 }),
  })

  const rulesQuery = useQuery({
    queryKey: ['timetable', 'rules', weekdayFilter, roomFilter],
    queryFn: () =>
      listLessonRules({
        weekday: weekdayFilter ? Number(weekdayFilter) : undefined,
        room: roomFilter || undefined,
        page_size: 100,
      }),
  })

  const offeringsQuery = useQuery({
    queryKey: ['timetable', 'offerings'],
    queryFn: () => listCourseOfferings({ page_size: 100 }),
  })

  const groupsQuery = useQuery({
    queryKey: ['timetable', 'groups'],
    queryFn: () => listAcademicGroups({ page_size: 100 }),
  })

  const teachersQuery = useQuery({
    queryKey: ['timetable', 'teachers'],
    queryFn: () =>
      listUsers({ user_type: 'teacher', is_active: 'true', page_size: 100 }),
  })

  const notifySaved = () => {
    setActionError(null)
    setSuccessMsg(t('timetable.messages.saved'))
  }

  const toggleRoomMutation = useMutation({
    mutationFn: (room: RoomItem) =>
      updateRoom(room.id, { is_active: !room.is_active }),
    onSuccess: () => {
      setPendingToggleRoom(null)
      notifySaved()
      void queryClient.invalidateQueries({ queryKey: ['timetable'] })
    },
    onError: (err) => {
      setPendingToggleRoom(null)
      setActionError(
        err instanceof ApiError ? err.message : t('timetable.errors.unexpected'),
      )
    },
  })

  const deleteRuleMutation = useMutation({
    mutationFn: deleteLessonRule,
    onSuccess: () => {
      setPendingDeleteRule(null)
      notifySaved()
      void queryClient.invalidateQueries({ queryKey: ['timetable'] })
    },
    onError: (err) => {
      setPendingDeleteRule(null)
      setActionError(
        err instanceof ApiError ? err.message : t('timetable.errors.unexpected'),
      )
    },
  })

  const rooms = roomsQuery.data?.results ?? []
  const schedules = schedulesQuery.data?.results ?? []
  const rules = rulesQuery.data?.results ?? []
  const activeRules = rules.filter((r) => r.is_active)
  const offerings = (offeringsQuery.data?.results ?? []).filter((o) => o.is_active)
  const groups = (groupsQuery.data?.results ?? []).filter((g) => g.is_active)
  const teachers = teachersQuery.data?.results ?? []

  const getQueryError = (err: unknown): string => {
    if (err instanceof ApiError) {
      if (err.status === 401) return t('auth.sessionExpired')
      if (err.status === 403) return t('timetable.errors.forbidden')
      return err.message
    }
    return t('timetable.errors.unexpected')
  }

  const tabs: { id: TimetableTab; label: string }[] = [
    { id: 'weekly', label: t('timetable.tabs.weekly') },
    { id: 'rules', label: t('timetable.tabs.rules') },
    { id: 'rooms', label: t('timetable.tabs.rooms') },
    { id: 'schedules', label: t('timetable.tabs.schedules') },
  ]

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-foreground">
            {t('timetable.title')}
          </h1>
          <p className="text-sm text-muted-foreground">
            {t('timetable.subtitle')}
          </p>
        </div>
        <Badge variant="success">{t('dashboard.apiReady')}</Badge>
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

      <div className="flex flex-wrap gap-2 border-b border-border pb-2">
        {tabs.map((tab) => (
          <Button
            key={tab.id}
            type="button"
            size="sm"
            variant={activeTab === tab.id ? 'default' : 'outline'}
            onClick={() => {
              setActiveTab(tab.id)
              setSuccessMsg(null)
              setActionError(null)
            }}
          >
            {tab.label}
          </Button>
        ))}
      </div>

      {activeTab === 'weekly' && (
        <div className="space-y-4">
          {rulesQuery.isLoading ? (
            <p className="py-8 text-center text-sm text-muted-foreground">
              {t('timetable.messages.loading')}
            </p>
          ) : rulesQuery.isError ? (
            <p role="alert" className="text-sm text-destructive">
              {getQueryError(rulesQuery.error)}
            </p>
          ) : activeRules.length === 0 ? (
            <Card>
              <CardContent className="py-8 text-center text-sm text-muted-foreground">
                {t('timetable.messages.emptyWeekly')}
              </CardContent>
            </Card>
          ) : (
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
              {[1, 2, 3, 4, 5, 6].map((day) => {
                const dayRules = activeRules.filter((r) => r.weekday === day)
                if (dayRules.length === 0) return null
                return (
                  <Card key={day}>
                    <CardHeader className="pb-3">
                      <div className="flex items-center gap-2">
                        <CalendarDays className="h-4 w-4 text-primary" />
                        <CardTitle className="text-base">
                          {t(`timetable.weekdays.${day}`)}
                        </CardTitle>
                      </div>
                    </CardHeader>
                    <CardContent className="space-y-2.5">
                      {dayRules.map((rule) => (
                        <div
                          key={rule.id}
                          className="space-y-1 rounded-md border border-border bg-muted/30 p-3 text-xs"
                        >
                          <div className="flex items-center justify-between font-medium">
                            <span className="font-mono text-primary">
                              {rule.start_time.slice(0, 5)}–
                              {rule.end_time.slice(0, 5)}
                            </span>
                            <Badge variant="muted">{rule.room_code}</Badge>
                          </div>
                          <div className="font-semibold text-foreground">
                            {rule.subject_code} — {rule.subject_name}
                          </div>
                          <div className="text-muted-foreground">
                            {rule.academic_groups.map((g) => g.code).join(', ') ||
                              '—'}
                          </div>
                          <div className="text-muted-foreground">
                            {rule.teachers.map((tc) => tc.name).join(', ') || '—'}
                          </div>
                        </div>
                      ))}
                    </CardContent>
                  </Card>
                )
              })}
            </div>
          )}
        </div>
      )}

      {activeTab === 'rules' && (
        <Card>
          <CardHeader className="flex flex-row items-center justify-between gap-2">
            <div>
              <CardTitle>{t('timetable.tabs.rules')}</CardTitle>
              <CardDescription>{t('timetable.rules.subtitle')}</CardDescription>
            </div>
            <Button
              type="button"
              size="sm"
              onClick={() => {
                setEditingRule(null)
                setRuleDialogOpen(true)
              }}
            >
              <Plus className="h-4 w-4" />
              {t('timetable.rules.createTitle')}
            </Button>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid gap-3 sm:grid-cols-2">
              <select
                aria-label={t('timetable.fields.weekday')}
                value={weekdayFilter}
                onChange={(e) => setWeekdayFilter(e.target.value)}
                className="flex h-10 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
              >
                <option value="">{t('timetable.filters.allWeekdays')}</option>
                {[1, 2, 3, 4, 5, 6].map((d) => (
                  <option key={d} value={d}>
                    {t(`timetable.weekdays.${d}`)}
                  </option>
                ))}
              </select>

              <select
                aria-label={t('timetable.fields.room')}
                value={roomFilter}
                onChange={(e) => setRoomFilter(e.target.value)}
                className="flex h-10 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
              >
                <option value="">{t('timetable.filters.allRooms')}</option>
                {rooms.map((r) => (
                  <option key={r.id} value={r.id}>
                    {r.code} — {r.name}
                  </option>
                ))}
              </select>
            </div>

            {rulesQuery.isLoading ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('timetable.messages.loading')}
              </p>
            ) : rules.length === 0 ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('academics.messages.empty')}
              </p>
            ) : (
              <div className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>{t('timetable.fields.weekday')}</TableHead>
                      <TableHead>{t('timetable.fields.time')}</TableHead>
                      <TableHead>{t('academics.fields.offering')}</TableHead>
                      <TableHead>{t('timetable.fields.room')}</TableHead>
                      <TableHead>{t('academics.fields.groups')}</TableHead>
                      <TableHead>{t('timetable.fields.teachers')}</TableHead>
                      <TableHead className="text-right">
                        {t('staffTeachers.table.actions')}
                      </TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {rules.map((rule) => (
                      <TableRow key={rule.id}>
                        <TableCell>
                          {t(`timetable.weekdays.${rule.weekday}`)}
                        </TableCell>
                        <TableCell className="font-mono text-xs">
                          #{rule.period_number} ({rule.start_time.slice(0, 5)}–
                          {rule.end_time.slice(0, 5)})
                        </TableCell>
                        <TableCell className="font-mono">
                          {rule.course_offering_code}
                        </TableCell>
                        <TableCell>{rule.room_code}</TableCell>
                        <TableCell>
                          {rule.academic_groups.map((g) => g.code).join(', ') ||
                            '—'}
                        </TableCell>
                        <TableCell>
                          {rule.teachers.map((tc) => tc.login_id).join(', ') ||
                            '—'}
                        </TableCell>
                        <TableCell className="text-right">
                          <div className="flex justify-end gap-1.5">
                            <Button
                              type="button"
                              size="sm"
                              variant="outline"
                              onClick={() => {
                                setEditingRule(rule)
                                setRuleDialogOpen(true)
                              }}
                            >
                              <Pencil className="h-3.5 w-3.5" />
                            </Button>
                            {rule.is_active && (
                              <Button
                                type="button"
                                size="sm"
                                variant="ghost"
                                aria-label={`${t('departments.members.remove')} ${rule.course_offering_code}`}
                                onClick={() => setPendingDeleteRule(rule)}
                              >
                                <Trash2 className="h-3.5 w-3.5 text-destructive" />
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
          </CardContent>
        </Card>
      )}

      {activeTab === 'rooms' && (
        <Card>
          <CardHeader className="flex flex-row items-center justify-between gap-2">
            <div>
              <CardTitle>{t('timetable.tabs.rooms')}</CardTitle>
              <CardDescription>{t('timetable.rooms.subtitle')}</CardDescription>
            </div>
            <Button
              type="button"
              size="sm"
              onClick={() => {
                setEditingRoom(null)
                setRoomDialogOpen(true)
              }}
            >
              <Plus className="h-4 w-4" />
              {t('timetable.rooms.createTitle')}
            </Button>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="relative max-w-sm">
              <Search className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
              <Input
                aria-label={t('staffTeachers.filters.search')}
                placeholder={t('departments.filters.searchPlaceholder')}
                className="pl-9"
                value={roomSearch}
                onChange={(e) => setRoomSearch(e.target.value)}
              />
            </div>

            {roomsQuery.isLoading ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('timetable.messages.loading')}
              </p>
            ) : rooms.length === 0 ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('academics.messages.empty')}
              </p>
            ) : (
              <div className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>{t('academics.fields.code')}</TableHead>
                      <TableHead>{t('academics.fields.name')}</TableHead>
                      <TableHead>{t('timetable.fields.building')}</TableHead>
                      <TableHead>{t('timetable.fields.capacity')}</TableHead>
                      <TableHead>{t('staffTeachers.table.status')}</TableHead>
                      <TableHead className="text-right">
                        {t('staffTeachers.table.actions')}
                      </TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {rooms.map((room) => (
                      <TableRow key={room.id}>
                        <TableCell className="font-mono font-semibold">
                          {room.code}
                        </TableCell>
                        <TableCell>{room.name}</TableCell>
                        <TableCell>{room.building || '—'}</TableCell>
                        <TableCell>{room.capacity}</TableCell>
                        <TableCell>
                          <Badge variant={room.is_active ? 'success' : 'muted'}>
                            {room.is_active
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
                              onClick={() => {
                                setEditingRoom(room)
                                setRoomDialogOpen(true)
                              }}
                            >
                              <Pencil className="h-3.5 w-3.5" />
                              {t('staffTeachers.actions.edit')}
                            </Button>
                            <Button
                              type="button"
                              size="sm"
                              variant={room.is_active ? 'outline' : 'default'}
                              onClick={() => setPendingToggleRoom(room)}
                            >
                              <Power className="h-3.5 w-3.5" />
                            </Button>
                          </div>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {activeTab === 'schedules' && (
        <Card>
          <CardHeader className="flex flex-row items-center justify-between gap-2">
            <div>
              <CardTitle>{t('timetable.tabs.schedules')}</CardTitle>
              <CardDescription>
                {t('timetable.schedules.subtitle')}
              </CardDescription>
            </div>
            <Button
              type="button"
              size="sm"
              onClick={() => setScheduleDialogOpen(true)}
            >
              <Clock className="h-4 w-4" />
              {t('timetable.schedules.createTitle')}
            </Button>
          </CardHeader>
          <CardContent className="space-y-4">
            {schedulesQuery.isLoading ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('timetable.messages.loading')}
              </p>
            ) : schedules.length === 0 ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('academics.messages.empty')}
              </p>
            ) : (
              <div className="grid gap-4 md:grid-cols-2">
                {schedules.map((sched) => (
                  <div
                    key={sched.id}
                    className="space-y-2 rounded-lg border border-border p-4"
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-semibold">{sched.name}</span>
                      <Badge variant={sched.is_active ? 'success' : 'muted'}>
                        {sched.is_active
                          ? t('staffTeachers.status.active')
                          : t('staffTeachers.status.inactive')}
                      </Badge>
                    </div>
                    <div className="space-y-1 text-xs">
                      {sched.periods.map((p) => (
                        <div
                          key={p.id}
                          className="flex items-center justify-between rounded bg-muted/40 px-2.5 py-1 font-mono"
                        >
                          <span>#{p.period_number}</span>
                          <span>
                            {p.start_time.slice(0, 5)} – {p.end_time.slice(0, 5)}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      )}

      <RoomFormDialog
        open={roomDialogOpen}
        onOpenChange={setRoomDialogOpen}
        editingRoom={editingRoom}
        onSaved={notifySaved}
      />

      <BellScheduleFormDialog
        open={scheduleDialogOpen}
        onOpenChange={setScheduleDialogOpen}
        onSaved={notifySaved}
      />

      <LessonRuleFormDialog
        open={ruleDialogOpen}
        onOpenChange={setRuleDialogOpen}
        editingRule={editingRule}
        offerings={offerings}
        rooms={rooms.filter((r) => r.is_active)}
        schedules={schedules.filter((s) => s.is_active)}
        groups={groups}
        teachers={teachers}
        onSaved={notifySaved}
      />

      <ConfirmationDialog
        open={pendingDeleteRule !== null}
        onOpenChange={(open) => {
          if (!open && !deleteRuleMutation.isPending) {
            setPendingDeleteRule(null)
          }
        }}
        title={t('timetable.confirm.deleteRuleTitle')}
        description={t('timetable.confirm.deleteRuleDesc', {
          course: pendingDeleteRule?.course_offering_code ?? '',
        })}
        confirmLabel={t('departments.members.remove')}
        cancelLabel={t('common.cancel')}
        onConfirm={() => {
          if (pendingDeleteRule) deleteRuleMutation.mutate(pendingDeleteRule.id)
        }}
        isPending={deleteRuleMutation.isPending}
        variant="destructive"
      />

      <ConfirmationDialog
        open={pendingToggleRoom !== null}
        onOpenChange={(open) => {
          if (!open && !toggleRoomMutation.isPending) {
            setPendingToggleRoom(null)
          }
        }}
        title={t('academics.confirm.toggleTitle')}
        description={t('academics.confirm.toggleDesc')}
        confirmLabel={
          pendingToggleRoom?.is_active
            ? t('staffTeachers.actions.deactivate')
            : t('staffTeachers.actions.activate')
        }
        cancelLabel={t('common.cancel')}
        onConfirm={() => {
          if (pendingToggleRoom) toggleRoomMutation.mutate(pendingToggleRoom)
        }}
        isPending={toggleRoomMutation.isPending}
        variant={pendingToggleRoom?.is_active ? 'destructive' : 'default'}
      />
    </div>
  )
}
