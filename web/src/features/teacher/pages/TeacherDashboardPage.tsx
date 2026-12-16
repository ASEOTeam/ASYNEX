import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'
import {
  AlertCircle,
  BookOpen,
  CalendarDays,
  ClipboardCheck,
  ListChecks,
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
  getTeacherTimetable,
  listTeacherCourses,
  listTeacherGroups,
  listTeacherLessonRules,
} from '@/features/teacher/api/teacherApi'

function todayIso(): string {
  return new Date().toISOString().slice(0, 10)
}

export function TeacherDashboardPage() {
  const { t } = useTranslation()
  const [selectedDate, setSelectedDate] = useState(todayIso)

  const coursesQuery = useQuery({
    queryKey: ['teacher', 'courses'],
    queryFn: listTeacherCourses,
  })

  const groupsQuery = useQuery({
    queryKey: ['teacher', 'groups'],
    queryFn: listTeacherGroups,
  })

  const rulesQuery = useQuery({
    queryKey: ['teacher', 'lesson-rules'],
    queryFn: listTeacherLessonRules,
  })

  const timetableQuery = useQuery({
    queryKey: ['teacher', 'timetable', selectedDate],
    queryFn: () => getTeacherTimetable(selectedDate),
  })

  const courses = coursesQuery.data ?? []
  const groups = groupsQuery.data ?? []
  const rules = rulesQuery.data ?? []
  const lessons = timetableQuery.data?.lessons ?? []

  const anyError =
    coursesQuery.error ??
    groupsQuery.error ??
    rulesQuery.error ??
    timetableQuery.error

  const getErrMsg = (err: unknown) => {
    if (err instanceof ApiError) {
      if (err.status === 401) return t('auth.sessionExpired')
      if (err.status === 403) return t('teacherWorkspace.errors.forbidden')
      return err.message
    }
    return t('teacherWorkspace.errors.unexpected')
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-foreground">
            {t('teacherWorkspace.title')}
          </h1>
          <p className="text-sm text-muted-foreground">
            {t('teacherWorkspace.subtitle')}
          </p>
        </div>
        <Badge variant="success">{t('dashboard.apiReady')}</Badge>
      </div>

      {anyError && (
        <div
          role="alert"
          className="flex items-start gap-2 rounded-md border border-destructive/40 bg-destructive/10 p-3 text-sm text-destructive"
        >
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
          <span>{getErrMsg(anyError)}</span>
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-3">
        <Card>
          <CardHeader className="pb-2">
            <CardDescription>{t('teacherWorkspace.stats.courses')}</CardDescription>
            <CardTitle className="flex items-center gap-2 text-2xl">
              <BookOpen className="h-5 w-5 text-primary" />
              {courses.length}
            </CardTitle>
          </CardHeader>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardDescription>{t('teacherWorkspace.stats.groups')}</CardDescription>
            <CardTitle className="flex items-center gap-2 text-2xl">
              <Users className="h-5 w-5 text-primary" />
              {groups.length}
            </CardTitle>
          </CardHeader>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardDescription>{t('teacherWorkspace.stats.rules')}</CardDescription>
            <CardTitle className="flex items-center gap-2 text-2xl">
              <CalendarDays className="h-5 w-5 text-primary" />
              {rules.length}
            </CardTitle>
          </CardHeader>
        </Card>
      </div>

      <Card>
        <CardHeader className="flex flex-wrap flex-row items-center justify-between gap-3">
          <div>
            <CardTitle>{t('teacherWorkspace.schedule.title')}</CardTitle>
            <CardDescription>
              {t('teacherWorkspace.schedule.subtitle')}
            </CardDescription>
          </div>
          <Input
            aria-label={t('teacherWorkspace.schedule.dateLabel')}
            type="date"
            className="w-44"
            value={selectedDate}
            onChange={(e) => setSelectedDate(e.target.value)}
          />
        </CardHeader>
        <CardContent>
          {timetableQuery.isLoading ? (
            <p className="py-6 text-center text-sm text-muted-foreground">
              {t('teacherWorkspace.messages.loading')}
            </p>
          ) : lessons.length === 0 ? (
            <p className="py-6 text-center text-sm text-muted-foreground">
              {t('teacherWorkspace.schedule.empty')}
            </p>
          ) : (
            <div className="space-y-3">
              {lessons.map((lesson) => (
                <div
                  key={lesson.id}
                  className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-border p-3 text-sm"
                >
                  <div className="space-y-0.5">
                    <div className="flex items-center gap-2">
                      <span className="font-mono font-semibold text-primary">
                        {lesson.start_time.slice(0, 5)}–
                        {lesson.end_time.slice(0, 5)}
                      </span>
                      <Badge variant="muted">{lesson.room.code}</Badge>
                      <span className="font-medium">
                        {lesson.subject.code} — {lesson.subject.name}
                      </span>
                    </div>
                    <div className="text-xs text-muted-foreground">
                      {lesson.course_offering_code} ·{' '}
                      {lesson.academic_group_codes.join(', ') || '—'}
                    </div>
                  </div>
                  <Link
                    to={`/dashboard/attendance?rule=${lesson.id}&date=${selectedDate}`}
                  >
                    <Button type="button" size="sm" variant="outline">
                      <ListChecks className="h-3.5 w-3.5" />
                      {t('teacherWorkspace.actions.takeAttendance')}
                    </Button>
                  </Link>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>{t('teacherWorkspace.courses.title')}</CardTitle>
            <CardDescription>
              {t('teacherWorkspace.courses.subtitle')}
            </CardDescription>
          </CardHeader>
          <CardContent>
            {coursesQuery.isLoading ? (
              <p className="text-sm text-muted-foreground">
                {t('teacherWorkspace.messages.loading')}
              </p>
            ) : courses.length === 0 ? (
              <p className="text-sm text-muted-foreground">
                {t('teacherWorkspace.courses.empty')}
              </p>
            ) : (
              <div className="space-y-2.5">
                {courses.map((c) => (
                  <div
                    key={c.id}
                    className="flex flex-wrap items-center justify-between gap-2 rounded-md border border-border p-3 text-sm"
                  >
                    <div>
                      <div className="font-mono font-semibold">{c.code}</div>
                      <div className="text-xs text-muted-foreground">
                        {c.subject_code} — {c.subject_name} ({c.academic_term_name})
                      </div>
                    </div>
                    <Link to={`/dashboard/grades?course=${c.id}`}>
                      <Button type="button" size="sm" variant="outline">
                        <ClipboardCheck className="h-3.5 w-3.5" />
                        {t('teacherWorkspace.actions.openGradebook')}
                      </Button>
                    </Link>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>{t('teacherWorkspace.groups.title')}</CardTitle>
            <CardDescription>
              {t('teacherWorkspace.groups.subtitle')}
            </CardDescription>
          </CardHeader>
          <CardContent>
            {groupsQuery.isLoading ? (
              <p className="text-sm text-muted-foreground">
                {t('teacherWorkspace.messages.loading')}
              </p>
            ) : groups.length === 0 ? (
              <p className="text-sm text-muted-foreground">
                {t('teacherWorkspace.groups.empty')}
              </p>
            ) : (
              <div className="flex flex-wrap gap-2">
                {groups.map((g) => (
                  <Badge key={g.id} variant="muted">
                    {g.code} — {g.name}
                  </Badge>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
