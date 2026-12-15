import { useTranslation } from 'react-i18next'
import { Building2, Info, ShieldCheck, UserCog } from 'lucide-react'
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
import {
  getPersonnelCapabilities,
  type PersonnelKind,
} from '@/features/staffTeachers/api/staffTeachersCapabilities'

interface PersonnelManagementViewProps {
  kind: PersonnelKind
}

export function PersonnelManagementView({
  kind,
}: PersonnelManagementViewProps) {
  const { t } = useTranslation()
  const { user, role } = useAuth()
  const capabilities = getPersonnelCapabilities(kind)

  const titleKey =
    kind === 'staff' ? 'staffTeachers.staffTitle' : 'staffTeachers.teacherTitle'
  const subtitleKey =
    kind === 'staff'
      ? 'staffTeachers.staffSubtitle'
      : 'staffTeachers.teacherSubtitle'

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-foreground">
            {t(titleKey)}
          </h1>
          <p className="text-sm text-muted-foreground">{t(subtitleKey)}</p>
        </div>
        <Badge variant="warning">{t('dashboard.apiMissing')}</Badge>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <div className="flex items-center gap-2">
              <UserCog className="h-5 w-5 text-primary" />
              <CardTitle>{t('staffTeachers.liveContextTitle')}</CardTitle>
            </div>
            <CardDescription>
              {t('staffTeachers.liveContextDescription')}
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-3 text-sm">
            {user ? (
              <>
                <div className="flex items-center justify-between">
                  <span className="text-muted-foreground">
                    {t('auth.loginId')}
                  </span>
                  <span className="font-mono font-medium text-foreground">
                    {user.login_id}
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-muted-foreground">
                    {t('staffTeachers.webRoleLabel')}
                  </span>
                  <Badge variant="default">{role ?? user.web_role ?? '—'}</Badge>
                </div>
                <div className="space-y-1.5 pt-1">
                  <div className="flex items-center gap-1.5 text-muted-foreground">
                    <Building2 className="h-4 w-4" />
                    <span>{t('dashboard.departments')}</span>
                  </div>
                  {user.memberships.length > 0 ? (
                    <div className="flex flex-wrap gap-1.5">
                      {user.memberships.map((m) => (
                        <Badge key={m.department_id} variant="muted">
                          {m.department_code} — {m.department_name}
                        </Badge>
                      ))}
                    </div>
                  ) : (
                    <p className="text-xs text-muted-foreground">
                      {t('dashboard.noDepartments')}
                    </p>
                  )}
                </div>
              </>
            ) : (
              <p className="text-xs text-muted-foreground">
                {t('staffTeachers.noUserContext')}
              </p>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <div className="flex items-center gap-2">
              <Info className="h-5 w-5 text-amber-600 dark:text-amber-400" />
              <CardTitle>{t('staffTeachers.backendNoticeTitle')}</CardTitle>
            </div>
            <CardDescription>
              {t('staffTeachers.backendNoticeDescription')}
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-2 text-xs text-muted-foreground">
            <div className="flex items-start gap-2 rounded-md border border-border bg-muted/40 p-3">
              <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
              <p>{t('staffTeachers.djangoAdminNote')}</p>
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>{t('staffTeachers.capabilitiesTitle')}</CardTitle>
          <CardDescription>
            {t('staffTeachers.capabilitiesDescription')}
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>{t('staffTeachers.table.capability')}</TableHead>
                  <TableHead>{t('staffTeachers.table.endpoint')}</TableHead>
                  <TableHead>{t('staffTeachers.table.status')}</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {capabilities.map((cap) => (
                  <TableRow key={cap.id}>
                    <TableCell className="font-medium">
                      {t(cap.labelKey)}
                    </TableCell>
                    <TableCell className="font-mono text-xs text-muted-foreground">
                      {cap.expectedEndpoint}
                    </TableCell>
                    <TableCell>
                      <Badge variant="warning">
                        {t('staffTeachers.statusMissing')}
                      </Badge>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
