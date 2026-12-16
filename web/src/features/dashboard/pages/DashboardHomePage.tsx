import { useQuery } from '@tanstack/react-query'
import {
  BookOpen,
  Building2,
  CalendarDays,
  ClipboardCheck,
  GraduationCap,
  KeyRound,
  ListChecks,
  Megaphone,
  UserCog,
} from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'

import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { listManagedAnnouncements } from '@/features/announcements/api/announcementsApi'
import { useAuth } from '@/features/auth/hooks/useAuth'
import { listDepartments } from '@/features/departments/api/departmentsApi'
import { listUsers } from '@/features/staffTeachers/api/staffTeachersApi'
import {
  getTeacherTimetable,
  listTeacherCourses,
  listTeacherGroups,
} from '@/features/teacher/api/teacherApi'

function formatCount(value: number | undefined, isLoading: boolean, isError: boolean) {
  if (isLoading) return '…'
  if (isError || value === undefined) return '—'
  return String(value)
}

export function DashboardHomePage() {
  const { t } = useTranslation()
  const { user, role } = useAuth()

  const staffCountQuery = useQuery({
    queryKey: ['dashboard', 'staff-count'],
    queryFn: () => listUsers({ user_type: 'staff', page_size: 1 }),
    enabled: role === 'admin',
  })

  const teacherCountQuery = useQuery({
    queryKey: ['dashboard', 'teacher-count'],
    queryFn: () => listUsers({ user_type: 'teacher', page_size: 1 }),
    enabled: role === 'admin',
  })

  const departmentCountQuery = useQuery({
    queryKey: ['dashboard', 'department-count'],
    queryFn: () => listDepartments({ page_size: 1 }),
    enabled: role === 'admin',
  })

  const announcementsCountQuery = useQuery({
    queryKey: ['dashboard', 'announcements-count'],
    queryFn: () => listManagedAnnouncements({ page_size: 1 }),
    enabled: role === 'admin' || role === 'staff',
    retry: false,
  })

  const teacherCoursesQuery = useQuery({
    queryKey: ['dashboard', 'teacher-courses'],
    queryFn: listTeacherCourses,
    enabled: role === 'teacher',
  })

  const teacherGroupsQuery = useQuery({
    queryKey: ['dashboard', 'teacher-groups'],
    queryFn: listTeacherGroups,
    enabled: role === 'teacher',
  })

  const teacherTimetableQuery = useQuery({
    queryKey: ['dashboard', 'teacher-timetable'],
    queryFn: () => getTeacherTimetable(),
    enabled: role === 'teacher',
  })

  if (!user || !role) return null

  const displayName =
    `${user.first_name} ${user.last_name}`.trim() || user.login_id

  return (
    <div className="mx-auto flex max-w-5xl flex-col gap-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">
          {t('dashboard.welcome', { name: displayName })}
        </h1>
        <p className="mt-1 text-sm text-[var(--muted-foreground)]">
          {t('app.subtitle')}
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>{t('dashboard.accountInfo')}</CardTitle>
            <CardDescription>{user.login_id}</CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col gap-2 text-sm">
            <div className="flex justify-between">
              <span className="text-[var(--muted-foreground)]">User Type</span>
              <span className="font-medium">{user.user_type}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-[var(--muted-foreground)]">Web Role</span>
              <Badge>{t(`roles.${role}`)}</Badge>
            </div>
            <div className="flex justify-between">
              <span className="text-[var(--muted-foreground)]">Email</span>
              <span className="font-medium">{user.email ?? '—'}</span>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>{t('dashboard.departments')}</CardTitle>
            <CardDescription>DepartmentMembership</CardDescription>
          </CardHeader>
          <CardContent>
            {user.memberships.length === 0 ? (
              <p className="text-sm text-[var(--muted-foreground)]">
                {t('dashboard.noDepartments')}
              </p>
            ) : (
              <div className="flex flex-wrap gap-2">
                {user.memberships.map((m) => (
                  <Badge key={m.department_id} variant="muted">
                    {m.department_code} — {m.department_name}
                  </Badge>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {role === 'admin' && (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <Card>
              <CardHeader className="pb-2">
                <CardDescription>{t('nav.staff')}</CardDescription>
                <CardTitle className="text-2xl">
                  {formatCount(
                    staffCountQuery.data?.count,
                    staffCountQuery.isLoading,
                    staffCountQuery.isError,
                  )}
                </CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader className="pb-2">
                <CardDescription>{t('nav.teachers')}</CardDescription>
                <CardTitle className="text-2xl">
                  {formatCount(
                    teacherCountQuery.data?.count,
                    teacherCountQuery.isLoading,
                    teacherCountQuery.isError,
                  )}
                </CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader className="pb-2">
                <CardDescription>{t('nav.departments')}</CardDescription>
                <CardTitle className="text-2xl">
                  {formatCount(
                    departmentCountQuery.data?.count,
                    departmentCountQuery.isLoading,
                    departmentCountQuery.isError,
                  )}
                </CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader className="pb-2">
                <CardDescription>{t('nav.announcements')}</CardDescription>
                <CardTitle className="text-2xl">
                  {formatCount(
                    announcementsCountQuery.data?.count,
                    announcementsCountQuery.isLoading,
                    announcementsCountQuery.isError,
                  )}
                </CardTitle>
              </CardHeader>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>{t('roles.admin')}</CardTitle>
              <CardDescription>{t('app.subtitle')}</CardDescription>
            </CardHeader>
            <CardContent className="flex flex-wrap gap-2">
              <Link to="/dashboard/staff">
                <Button type="button" variant="outline" size="sm">
                  <UserCog className="h-4 w-4" />
                  {t('nav.staff')}
                </Button>
              </Link>
              <Link to="/dashboard/teachers">
                <Button type="button" variant="outline" size="sm">
                  <GraduationCap className="h-4 w-4" />
                  {t('nav.teachers')}
                </Button>
              </Link>
              <Link to="/dashboard/departments">
                <Button type="button" variant="outline" size="sm">
                  <Building2 className="h-4 w-4" />
                  {t('nav.departments')}
                </Button>
              </Link>
              <Link to="/dashboard/academics">
                <Button type="button" variant="outline" size="sm">
                  <BookOpen className="h-4 w-4" />
                  {t('nav.academics')}
                </Button>
              </Link>
              <Link to="/dashboard/timetable">
                <Button type="button" variant="outline" size="sm">
                  <CalendarDays className="h-4 w-4" />
                  {t('nav.timetable')}
                </Button>
              </Link>
              <Link to="/dashboard/students">
                <Button type="button" variant="outline" size="sm">
                  <GraduationCap className="h-4 w-4" />
                  {t('nav.students')}
                </Button>
              </Link>
              <Link to="/dashboard/announcements">
                <Button type="button" variant="outline" size="sm">
                  <Megaphone className="h-4 w-4" />
                  {t('nav.announcements')}
                </Button>
              </Link>
            </CardContent>
          </Card>
        </>
      )}

      {role === 'staff' && (
        <>
          <div className="grid gap-4 sm:grid-cols-2">
            <Card>
              <CardHeader className="pb-2">
                <CardDescription>{t('dashboard.departments')}</CardDescription>
                <CardTitle className="text-2xl">
                  {user.memberships.length}
                </CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader className="pb-2">
                <CardDescription>{t('nav.announcements')}</CardDescription>
                <CardTitle className="text-2xl">
                  {formatCount(
                    announcementsCountQuery.data?.count,
                    announcementsCountQuery.isLoading,
                    announcementsCountQuery.isError,
                  )}
                </CardTitle>
              </CardHeader>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>{t('roles.staff')}</CardTitle>
              <CardDescription>{t('app.subtitle')}</CardDescription>
            </CardHeader>
            <CardContent className="flex flex-wrap gap-2">
              <Link to="/dashboard/students">
                <Button type="button" variant="outline" size="sm">
                  <GraduationCap className="h-4 w-4" />
                  {t('nav.students')}
                </Button>
              </Link>
              <Link to="/dashboard/activation-codes">
                <Button type="button" variant="outline" size="sm">
                  <KeyRound className="h-4 w-4" />
                  {t('nav.activationCodes')}
                </Button>
              </Link>
              <Link to="/dashboard/announcements">
                <Button type="button" variant="outline" size="sm">
                  <Megaphone className="h-4 w-4" />
                  {t('nav.announcements')}
                </Button>
              </Link>
            </CardContent>
          </Card>
        </>
      )}

      {role === 'teacher' && (
        <>
          <div className="grid gap-4 sm:grid-cols-3">
            <Card>
              <CardHeader className="pb-2">
                <CardDescription>{t('teacherWorkspace.stats.courses')}</CardDescription>
                <CardTitle className="text-2xl">
                  {formatCount(
                    teacherCoursesQuery.data?.length,
                    teacherCoursesQuery.isLoading,
                    teacherCoursesQuery.isError,
                  )}
                </CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader className="pb-2">
                <CardDescription>{t('teacherWorkspace.stats.groups')}</CardDescription>
                <CardTitle className="text-2xl">
                  {formatCount(
                    teacherGroupsQuery.data?.length,
                    teacherGroupsQuery.isLoading,
                    teacherGroupsQuery.isError,
                  )}
                </CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader className="pb-2">
                <CardDescription>{t('teacherWorkspace.schedule.title')}</CardDescription>
                <CardTitle className="text-2xl">
                  {formatCount(
                    teacherTimetableQuery.data?.count,
                    teacherTimetableQuery.isLoading,
                    teacherTimetableQuery.isError,
                  )}
                </CardTitle>
              </CardHeader>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>{t('roles.teacher')}</CardTitle>
              <CardDescription>{t('app.subtitle')}</CardDescription>
            </CardHeader>
            <CardContent className="flex flex-wrap gap-2">
              <Link to="/dashboard/teacher">
                <Button type="button" variant="outline" size="sm">
                  <BookOpen className="h-4 w-4" />
                  {t('nav.teacherWorkspace')}
                </Button>
              </Link>
              <Link to="/dashboard/attendance">
                <Button type="button" variant="outline" size="sm">
                  <ListChecks className="h-4 w-4" />
                  {t('nav.attendance')}
                </Button>
              </Link>
              <Link to="/dashboard/grades">
                <Button type="button" variant="outline" size="sm">
                  <ClipboardCheck className="h-4 w-4" />
                  {t('nav.grades')}
                </Button>
              </Link>
            </CardContent>
          </Card>
        </>
      )}
    </div>
  )
}
