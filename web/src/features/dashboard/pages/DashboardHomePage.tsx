import { useTranslation } from 'react-i18next'

import { Badge } from '@/components/ui/badge'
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
import { useAuth } from '@/features/auth/hooks/useAuth'

import { DashboardLayout } from '../components/DashboardLayout'

const BACKEND_CAPABILITIES = [
  {
    module: 'Authentication (/auth/login, /me, /refresh, /logout)',
    ready: true,
  },
  {
    module: 'Student Provisioning & Activation Reissue',
    ready: true,
  },
  {
    module: 'Announcements (Create, Publish, Archive)',
    ready: true,
  },
  {
    module: 'Attendance & Grading Write/Detail APIs',
    ready: true,
  },
  {
    module: 'Teacher Lessons/Courses & Department/Student List APIs',
    ready: false,
  },
] as const

export function DashboardHomePage() {
  const { t } = useTranslation()
  const { user, role } = useAuth()

  if (!user || !role) return null

  const displayName =
    `${user.first_name} ${user.last_name}`.trim() || user.login_id

  return (
    <DashboardLayout>
      <div className="mx-auto flex max-w-5xl flex-col gap-6">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">
            {t('dashboard.welcome', { name: displayName })}
          </h1>
          <p className="mt-1 text-sm text-[var(--muted-foreground)]">
            {t('dashboard.sprintNote')}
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

        <Card>
          <CardHeader>
            <CardTitle>{t('dashboard.backendStatus')}</CardTitle>
          </CardHeader>
          <CardContent className="p-0">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Module</TableHead>
                  <TableHead>Status</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {BACKEND_CAPABILITIES.map((item) => (
                  <TableRow key={item.module}>
                    <TableCell className="font-medium">{item.module}</TableCell>
                    <TableCell>
                      <Badge variant={item.ready ? 'success' : 'warning'}>
                        {item.ready
                          ? t('dashboard.apiReady')
                          : t('dashboard.apiMissing')}
                      </Badge>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      </div>
    </DashboardLayout>
  )
}
