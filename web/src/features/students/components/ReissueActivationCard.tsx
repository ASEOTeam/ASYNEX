import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useMutation } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { AlertCircle, KeyRound, ShieldAlert } from 'lucide-react'
import { ApiError } from '@/api/client'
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
  reissueStudentActivation,
  type ReissueActivationRequest,
  type StudentActivationCodeResponse,
} from '@/features/students/api/studentsApi'
import { ConfirmationDialog } from '@/features/students/components/ConfirmationDialog'
import { OneTimeCodeDialog } from '@/features/students/components/OneTimeCodeDialog'

const reissueSchema = z.object({
  login_id: z
    .string()
    .trim()
    .min(1, 'students.validation.loginIdRequired')
    .max(50, 'students.validation.loginIdMax'),
})

type ReissueFormValues = z.infer<typeof reissueSchema>

export function ReissueActivationCard() {
  const { t } = useTranslation()
  const [pendingPayload, setPendingPayload] =
    useState<ReissueActivationRequest | null>(null)
  const [reissuedResult, setReissuedResult] =
    useState<StudentActivationCodeResponse | null>(null)
  const [formError, setFormError] = useState<string | null>(null)

  const form = useForm<ReissueFormValues>({
    resolver: zodResolver(reissueSchema),
    defaultValues: {
      login_id: '',
    },
  })

  const mutation = useMutation({
    mutationFn: reissueStudentActivation,
    onSuccess: (data) => {
      setPendingPayload(null)
      setFormError(null)
      form.reset()
      setReissuedResult(data)
    },
    onError: (err) => {
      setPendingPayload(null)
      if (err instanceof ApiError) {
        if (err.status === 403) {
          setFormError(t('students.errors.forbidden'))
          return
        }
        const loginErrors = err.fieldErrors.login_id
        if (loginErrors && loginErrors.length > 0) {
          form.setError('login_id', { type: 'server', message: loginErrors[0] })
          return
        }
        setFormError(err.message)
        return
      }
      setFormError(t('students.errors.unexpected'))
    },
  })

  const handleFormSubmit = form.handleSubmit((values) => {
    setFormError(null)
    setPendingPayload({ login_id: values.login_id.trim() })
  })

  const handleConfirm = () => {
    if (!pendingPayload) return
    mutation.mutate(pendingPayload)
  }

  const translateError = (message?: string) => {
    if (!message) return undefined
    return message.startsWith('students.') ? t(message) : message
  }

  return (
    <>
      <Card>
        <CardHeader>
          <div className="flex items-center gap-2">
            <KeyRound className="h-5 w-5 text-primary" />
            <CardTitle>{t('students.reissue.title')}</CardTitle>
          </div>
          <CardDescription>
            {t('students.reissue.description')}
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleFormSubmit} className="space-y-4" noValidate>
            {formError && (
              <div
                role="alert"
                className="flex items-start gap-2.5 rounded-md border border-destructive/40 bg-destructive/10 p-3 text-sm text-destructive"
              >
                <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
                <span>{formError}</span>
              </div>
            )}

            <div className="space-y-1.5">
              <Label htmlFor="reissue-login-id">
                {t('students.fields.loginId')} *
              </Label>
              <Input
                id="reissue-login-id"
                placeholder={t('students.placeholders.loginId')}
                autoComplete="off"
                {...form.register('login_id')}
              />
              {form.formState.errors.login_id && (
                <p className="text-xs text-destructive">
                  {translateError(form.formState.errors.login_id.message)}
                </p>
              )}
            </div>

            <div className="flex items-start gap-2 rounded-md border border-amber-500/30 bg-amber-500/10 p-3 text-xs text-amber-800 dark:text-amber-300">
              <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0" />
              <span>{t('students.reissue.invalidationNote')}</span>
            </div>

            <Button type="submit" disabled={mutation.isPending}>
              {mutation.isPending
                ? t('students.reissue.submitting')
                : t('students.reissue.submit')}
            </Button>
          </form>
        </CardContent>
      </Card>

      <ConfirmationDialog
        open={pendingPayload !== null}
        onOpenChange={(open) => {
          if (!open && !mutation.isPending) setPendingPayload(null)
        }}
        title={t('students.reissue.confirmTitle')}
        description={t('students.reissue.confirmDescription', {
          loginId: pendingPayload?.login_id ?? '',
        })}
        confirmLabel={t('students.reissue.confirmAction')}
        cancelLabel={t('common.cancel')}
        onConfirm={handleConfirm}
        isPending={mutation.isPending}
        variant="destructive"
      />

      <OneTimeCodeDialog
        result={reissuedResult}
        mode="reissue"
        onClose={() => setReissuedResult(null)}
      />
    </>
  )
}
