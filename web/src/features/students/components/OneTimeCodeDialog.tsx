import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Check, Copy, ShieldAlert } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogTitle,
} from '@/components/ui/dialog'
import type { StudentActivationCodeResponse } from '@/features/students/api/studentsApi'

interface OneTimeCodeDialogProps {
  result: StudentActivationCodeResponse | null
  mode: 'provision' | 'reissue'
  onClose: () => void
}

export function OneTimeCodeDialog({
  result,
  mode,
  onClose,
}: OneTimeCodeDialogProps) {
  const { t } = useTranslation()
  const [copied, setCopied] = useState(false)

  const handleOpenChange = (open: boolean) => {
    if (!open) {
      setCopied(false)
      onClose()
    }
  }

  const handleCopy = async () => {
    if (!result) return
    try {
      await navigator.clipboard.writeText(result.activation_code)
      setCopied(true)
    } catch {
      setCopied(false)
    }
  }

  const fullName = result
    ? [result.first_name, result.last_name].filter(Boolean).join(' ')
    : ''

  const formattedExpiry = result
    ? new Date(result.expires_at).toLocaleString()
    : ''

  return (
    <Dialog open={result !== null} onOpenChange={handleOpenChange}>
      <DialogContent>
        <div className="space-y-4">
          <div className="space-y-1">
            <div className="flex items-center gap-2">
              <DialogTitle>
                {mode === 'provision'
                  ? t('students.codeDialog.provisionTitle')
                  : t('students.codeDialog.reissueTitle')}
              </DialogTitle>
              <Badge variant="success">
                {t('students.codeDialog.oneTimeBadge')}
              </Badge>
            </div>
            <DialogDescription>
              {mode === 'provision'
                ? t('students.codeDialog.provisionSubtitle')
                : t('students.codeDialog.reissueSubtitle')}
            </DialogDescription>
          </div>

          {result && (
            <div className="space-y-3 rounded-md border border-border bg-muted/40 p-4">
              <div className="flex items-center justify-between text-sm">
                <span className="text-muted-foreground">
                  {t('students.fields.loginId')}
                </span>
                <span className="font-mono font-semibold text-foreground">
                  {result.login_id}
                </span>
              </div>

              {fullName && (
                <div className="flex items-center justify-between text-sm">
                  <span className="text-muted-foreground">
                    {t('students.codeDialog.studentName')}
                  </span>
                  <span className="font-medium text-foreground">
                    {fullName}
                  </span>
                </div>
              )}

              <div className="space-y-1.5 pt-1">
                <span className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                  {t('students.codeDialog.activationCode')}
                </span>
                <div className="flex items-center justify-between gap-2 rounded-md border border-border bg-background px-3 py-2">
                  <code
                    data-testid="one-time-activation-code"
                    className="select-all font-mono text-base font-bold tracking-wider text-foreground"
                  >
                    {result.activation_code}
                  </code>
                  <Button
                    type="button"
                    size="sm"
                    variant="outline"
                    onClick={() => {
                      void handleCopy()
                    }}
                  >
                    {copied ? (
                      <>
                        <Check className="h-4 w-4 text-emerald-600" />
                        {t('students.codeDialog.copied')}
                      </>
                    ) : (
                      <>
                        <Copy className="h-4 w-4" />
                        {t('students.codeDialog.copy')}
                      </>
                    )}
                  </Button>
                </div>
              </div>

              <div className="flex items-center justify-between text-xs text-muted-foreground">
                <span>{t('students.codeDialog.expiresAt')}</span>
                <span>{formattedExpiry}</span>
              </div>
            </div>
          )}

          <div className="flex items-start gap-2.5 rounded-md border border-amber-500/30 bg-amber-500/10 p-3 text-xs text-amber-800 dark:text-amber-300">
            <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0" />
            <p>{t('students.codeDialog.securityWarning')}</p>
          </div>

          <div className="flex justify-end">
            <Button
              type="button"
              onClick={() => handleOpenChange(false)}
            >
              {t('students.codeDialog.done')}
            </Button>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  )
}
