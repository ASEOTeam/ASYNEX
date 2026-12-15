import { useTranslation } from 'react-i18next'
import { Badge } from '@/components/ui/badge'
import { ReissueActivationCard } from '@/features/students/components/ReissueActivationCard'

export function ActivationCodesPage() {
  const { t } = useTranslation()

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-foreground">
            {t('students.activationPageTitle')}
          </h1>
          <p className="text-sm text-muted-foreground">
            {t('students.activationPageSubtitle')}
          </p>
        </div>
        <Badge variant="success">{t('dashboard.apiReady')}</Badge>
      </div>

      <div className="max-w-xl">
        <ReissueActivationCard />
      </div>
    </div>
  )
}
