import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { useSearchParams } from 'react-router-dom'
import { AlertCircle, CheckCircle2, ListChecks, Play } from 'lucide-react'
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
import { Label } from '@/components/ui/label'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import {
  getAttendanceSessionRoster,
  openAttendanceSession,
  submitAttendanceRecords,
  type AttendanceShortCode,
} from '@/features/attendance/api/attendanceApi'
import { listTeacherLessonRules } from '@/features/teacher/api/teacherApi'

export function TeacherAttendancePage() {
  const { t } = useTranslation()
  const [searchParams] = useSearchParams()
  const queryClient = useQueryClient()

  const [selectedRuleId, setSelectedRuleId] = useState(
    () => searchParams.get('rule') ?? '',
  )
  const [lessonDate, setLessonDate] = useState(
    () => searchParams.get('date') ?? new Date().toISOString().slice(0, 10),
  )
  const [sessionId, setSessionId] = useState<string | null>(null)
  const [resumeIdInput, setResumeIdInput] = useState('')
  const [draftStatuses, setDraftStatuses] = useState<
    Record<string, AttendanceShortCode>
  >({})
  const [draftNotes, setDraftNotes] = useState<Record<string, string>>({})
  const [successMsg, setSuccessMsg] = useState<string | null>(null)
  const [actionError, setActionError] = useState<string | null>(null)

  const rulesQuery = useQuery({
    queryKey: ['teacher', 'lesson-rules'],
    queryFn: listTeacherLessonRules,
  })

  const rosterQuery = useQuery({
    queryKey: ['attendance', 'roster', sessionId],
    queryFn: () => getAttendanceSessionRoster(sessionId as string),
    enabled: sessionId !== null,
  })

  const openMutation = useMutation({
    mutationFn: openAttendanceSession,
    onSuccess: (session) => {
      setSessionId(session.id)
      setActionError(null)
      setSuccessMsg(t('attendance.messages.sessionOpened'))
      setDraftStatuses({})
      setDraftNotes({})
    },
    onError: (err) => {
      setActionError(
        err instanceof ApiError ? err.message : t('attendance.errors.unexpected'),
      )
    },
  })

  const saveMutation = useMutation({
    mutationFn: ({
      id,
      records,
    }: {
      id: string
      records: { student: string; status: AttendanceShortCode; note?: string }[]
    }) => submitAttendanceRecords(id, { records }),
    onSuccess: (res) => {
      setActionError(null)
      setSuccessMsg(
        t('attendance.messages.saved', { count: res.updated_count }),
      )
      void queryClient.invalidateQueries({
        queryKey: ['attendance', 'roster', sessionId],
      })
    },
    onError: (err) => {
      setActionError(
        err instanceof ApiError ? err.message : t('attendance.errors.unexpected'),
      )
    },
  })

  const rules = rulesQuery.data ?? []
  const roster = rosterQuery.data?.roster ?? []
  const activeSession = rosterQuery.data?.session

  const handleSaveRecords = () => {
    if (!sessionId) return
    const records = roster
      .map((stu) => {
        const chosen = draftStatuses[stu.student_id] ?? stu.status_code
        if (!chosen) return null
        return {
          student: stu.student_id,
          status: chosen,
          note: draftNotes[stu.student_id] ?? stu.note ?? '',
        }
      })
      .filter((r): r is NonNullable<typeof r> => r !== null)

    if (records.length === 0) {
      setActionError(t('attendance.errors.noRecordsSelected'))
      return
    }
    setActionError(null)
    saveMutation.mutate({ id: sessionId, records })
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-foreground">
            {t('attendance.title')}
          </h1>
          <p className="text-sm text-muted-foreground">
            {t('attendance.subtitle')}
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

      <Card>
        <CardHeader>
          <CardTitle>{t('attendance.session.title')}</CardTitle>
          <CardDescription>{t('attendance.session.subtitle')}</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-3 md:grid-cols-3">
            <div className="space-y-1">
              <Label htmlFor="att-rule">{t('attendance.fields.lessonRule')}</Label>
              <select
                id="att-rule"
                value={selectedRuleId}
                onChange={(e) => setSelectedRuleId(e.target.value)}
                className="flex h-10 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
              >
                <option value="">{t('attendance.placeholders.selectRule')}</option>
                {rules.map((r) => (
                  <option key={r.id} value={r.id}>
                    {r.course_offering_code} · #{r.period_number} ({r.room_code})
                  </option>
                ))}
              </select>
            </div>

            <div className="space-y-1">
              <Label htmlFor="att-date">{t('attendance.fields.date')}</Label>
              <Input
                id="att-date"
                type="date"
                value={lessonDate}
                onChange={(e) => setLessonDate(e.target.value)}
              />
            </div>

            <div className="flex items-end">
              <Button
                type="button"
                className="w-full"
                disabled={
                  !selectedRuleId || !lessonDate || openMutation.isPending
                }
                onClick={() => {
                  setSuccessMsg(null)
                  setActionError(null)
                  openMutation.mutate({
                    lesson_rule: selectedRuleId,
                    lesson_date: lessonDate,
                  })
                }}
              >
                <Play className="h-4 w-4" />
                {t('attendance.actions.openSession')}
              </Button>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2 border-t border-border pt-3">
            <Input
              aria-label={t('attendance.fields.sessionId')}
              placeholder={t('attendance.placeholders.sessionId')}
              className="max-w-xs font-mono text-xs"
              value={resumeIdInput}
              onChange={(e) => setResumeIdInput(e.target.value)}
            />
            <Button
              type="button"
              size="sm"
              variant="outline"
              disabled={!resumeIdInput.trim()}
              onClick={() => {
                setActionError(null)
                setSuccessMsg(null)
                setSessionId(resumeIdInput.trim())
              }}
            >
              {t('attendance.actions.loadSession')}
            </Button>
          </div>
        </CardContent>
      </Card>

      {sessionId && (
        <Card>
          <CardHeader className="flex flex-wrap flex-row items-center justify-between gap-3">
            <div>
              <CardTitle>{t('attendance.roster.title')}</CardTitle>
              <CardDescription>
                {activeSession
                  ? `${activeSession.course_offering_code} · ${activeSession.lesson_date} · ${activeSession.room_code}`
                  : sessionId}
              </CardDescription>
            </div>
            <Button
              type="button"
              disabled={roster.length === 0 || saveMutation.isPending}
              onClick={handleSaveRecords}
            >
              <ListChecks className="h-4 w-4" />
              {t('attendance.actions.saveRecords')}
            </Button>
          </CardHeader>
          <CardContent>
            {rosterQuery.isLoading ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('attendance.messages.loadingRoster')}
              </p>
            ) : rosterQuery.isError ? (
              <p role="alert" className="text-sm text-destructive">
                {rosterQuery.error instanceof ApiError
                  ? rosterQuery.error.message
                  : t('attendance.errors.unexpected')}
              </p>
            ) : roster.length === 0 ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                {t('attendance.messages.emptyRoster')}
              </p>
            ) : (
              <div className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>{t('auth.loginId')}</TableHead>
                      <TableHead>{t('staffTeachers.detail.fullName')}</TableHead>
                      <TableHead>{t('staffTeachers.table.status')}</TableHead>
                      <TableHead>{t('attendance.fields.note')}</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {roster.map((stu) => {
                      const currentCode =
                        draftStatuses[stu.student_id] ?? stu.status_code ?? ''
                      const currentNote =
                        draftNotes[stu.student_id] ?? stu.note ?? ''

                      return (
                        <TableRow key={stu.student_id}>
                          <TableCell className="font-mono font-medium">
                            {stu.login_id}
                          </TableCell>
                          <TableCell>{stu.full_name}</TableCell>
                          <TableCell>
                            <select
                              aria-label={`${t('staffTeachers.table.status')} ${stu.login_id}`}
                              value={currentCode}
                              onChange={(e) =>
                                setDraftStatuses((prev) => ({
                                  ...prev,
                                  [stu.student_id]: e.target
                                    .value as AttendanceShortCode,
                                }))
                              }
                              className="h-9 rounded-md border border-[var(--border)] bg-[var(--card)] px-2 text-xs"
                            >
                              <option value="">
                                {t('attendance.statuses.unmarked')}
                              </option>
                              <option value="P">{t('attendance.statuses.P')}</option>
                              <option value="A">{t('attendance.statuses.A')}</option>
                              <option value="E">{t('attendance.statuses.E')}</option>
                              <option value="L">{t('attendance.statuses.L')}</option>
                            </select>
                          </TableCell>
                          <TableCell>
                            <Input
                              aria-label={`${t('attendance.fields.note')} ${stu.login_id}`}
                              value={currentNote}
                              onChange={(e) =>
                                setDraftNotes((prev) => ({
                                  ...prev,
                                  [stu.student_id]: e.target.value,
                                }))
                              }
                              className="h-9 text-xs"
                            />
                          </TableCell>
                        </TableRow>
                      )
                    })}
                  </TableBody>
                </Table>
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  )
}
