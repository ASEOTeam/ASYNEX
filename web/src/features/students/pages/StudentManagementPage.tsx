import { useTranslation } from 'react-i18next'
import { Info } from 'lucide-react'
import { Badge } from '@/components/ui/badge'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { ProvisionStudentCard } from '@/features/students/components/ProvisionStudentCard'
import { ReissueActivationCard } from '@/features/students/components/ReissueActivationCard'

export function StudentManagementPage() {
  const { t } = useTranslation()

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-foreground">
            {t('students.pageTitle')}
          </h1>
          <p className="text-sm text-muted-foreground">
            {t('students.pageSubtitle')}
          </p>
        </div>
        <Badge variant="success">{t('dashboard.apiReady')}</Badge>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <ProvisionStudentCard />
        <ReissueActivationCard />
      </div>

      <Card>
        <CardHeader>
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Info className="h-5 w-5 text-muted-foreground" />
              <CardTitle>{t('students.directory.title')}</CardTitle>
            </div>
            <Badge variant="warning">{t('dashboard.apiMissing')}</Badge>
          </div>
          <CardDescription>
            {t('students.directory.description')}
          </CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-xs font-mono text-muted-foreground">
            GET /api/v1/accounts/students/ — {t('students.directory.endpointMissing')}
          </p>
        </CardContent>
      </Card>
    </div>
  )
}
