import { useTranslation } from 'react-i18next'

import { Badge } from '@/components/ui/badge'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'

import { DashboardLayout } from '../components/DashboardLayout'

interface ModulePlaceholderPageProps {
  titleKey: string
  apiReady: boolean
  endpointNote: string
}

export function ModulePlaceholderPage({
  titleKey,
  apiReady,
  endpointNote,
}: ModulePlaceholderPageProps) {
  const { t } = useTranslation()

  return (
    <DashboardLayout>
      <div className="mx-auto max-w-3xl">
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between gap-2">
              <CardTitle>{t(titleKey)}</CardTitle>
              <Badge variant={apiReady ? 'success' : 'warning'}>
                {apiReady ? t('dashboard.apiReady') : t('dashboard.apiMissing')}
              </Badge>
            </div>
            <CardDescription>{t('dashboard.modulePlaceholderTitle')}</CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col gap-3 text-sm text-[var(--muted-foreground)]">
            <p>{t('dashboard.modulePlaceholderBody')}</p>
            <code className="rounded-md bg-[var(--muted)] px-3 py-2 text-xs text-[var(--foreground)]">
              {endpointNote}
            </code>
          </CardContent>
        </Card>
      </div>
    </DashboardLayout>
  )
}
