import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useMutation } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { AlertCircle, ShieldCheck, UserPlus } from 'lucide-react'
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
  provisionStudent,
  type ProvisionStudentRequest,
  type StudentActivationCodeResponse,
} from '@/features/students/api/studentsApi'
import { ConfirmationDialog } from '@/features/students/components/ConfirmationDialog'
import { OneTimeCodeDialog } from '@/features/students/components/OneTimeCodeDialog'

const provisionSchema = z.object({
  login_id: z
    .string()
    .trim()
    .min(1, 'students.validation.loginIdRequired')
    .max(50, 'students.validation.loginIdMax'),
  first_name: z
    .string()
    .trim()
    .max(150, 'students.validation.firstNameMax')
    .optional(),
  last_name: z
    .string()
    .trim()
    .max(150, 'students.validation.lastNameMax')
    .optional(),
  email: z
    .string()
    .trim()
    .max(255, 'students.validation.emailMax')
    .refine(
      (val) => val === '' || z.string().email().safeParse(val).success,
      'students.validation.emailInvalid',
    )
    .optional(),
})

type ProvisionFormValues = z.infer<typeof provisionSchema>

function buildPayload(values: ProvisionFormValues): ProvisionStudentRequest {
  const payload: ProvisionStudentRequest = {
    login_id: values.login_id.trim(),
  }
  const firstName = values.first_name?.trim()
  const lastName = values.last_name?.trim()
  const email = values.email?.trim()
  if (firstName) payload.first_name = firstName
  if (lastName) payload.last_name = lastName
  if (email) payload.email = email
  return payload
}

export function ProvisionStudentCard() {
  const { t } = useTranslation()
  const [pendingPayload, setPendingPayload] =
    useState<ProvisionStudentRequest | null>(null)
  const [createdResult, setCreatedResult] =
    useState<StudentActivationCodeResponse | null>(null)
  const [formError, setFormError] = useState<string | null>(null)

  const form = useForm<ProvisionFormValues>({
    resolver: zodResolver(provisionSchema),
    defaultValues: {
      login_id: '',
      first_name: '',
      last_name: '',
      email: '',
    },
  })

  const mutation = useMutation({
    mutationFn: provisionStudent,
    onSuccess: (data) => {
      setPendingPayload(null)
      setFormError(null)
      form.reset()
      setCreatedResult(data)
    },
    onError: (err) => {
      setPendingPayload(null)
      if (err instanceof ApiError) {
        if (err.status === 403) {
          setFormError(t('students.errors.forbidden'))
          return
        }
        const fieldKeys = ['login_id', 'first_name', 'last_name', 'email'] as const
        let mappedField = false
        for (const key of fieldKeys) {
          const messages = err.fieldErrors[key]
          if (messages && messages.length > 0) {
            form.setError(key, { type: 'server', message: messages[0] })
            mappedField = true
          }
        }
        if (!mappedField || err.fieldErrors.non_field_errors || err.fieldErrors.detail) {
          setFormError(err.message)
        }
        return
      }
      setFormError(t('students.errors.unexpected'))
    },
  })

  const handleFormSubmit = form.handleSubmit((values) => {
    setFormError(null)
    setPendingPayload(buildPayload(values))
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
            <UserPlus className="h-5 w-5 text-primary" />
            <CardTitle>{t('students.provision.title')}</CardTitle>
          </div>
          <CardDescription>
            {t('students.provision.description')}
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
              <Label htmlFor="provision-login-id">
                {t('students.fields.loginId')} *
              </Label>
              <Input
                id="provision-login-id"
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

            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="provision-first-name">
                  {t('students.fields.firstName')}
                </Label>
                <Input
                  id="provision-first-name"
                  placeholder={t('students.placeholders.firstName')}
                  {...form.register('first_name')}
                />
                {form.formState.errors.first_name && (
                  <p className="text-xs text-destructive">
                    {translateError(form.formState.errors.first_name.message)}
                  </p>
                )}
              </div>

              <div className="space-y-1.5">
                <Label htmlFor="provision-last-name">
                  {t('students.fields.lastName')}
                </Label>
                <Input
                  id="provision-last-name"
                  placeholder={t('students.placeholders.lastName')}
                  {...form.register('last_name')}
                />
                {form.formState.errors.last_name && (
                  <p className="text-xs text-destructive">
                    {translateError(form.formState.errors.last_name.message)}
                  </p>
                )}
              </div>
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="provision-email">
                {t('students.fields.email')}
              </Label>
              <Input
                id="provision-email"
                type="email"
                placeholder={t('students.placeholders.email')}
                {...form.register('email')}
              />
              {form.formState.errors.email && (
                <p className="text-xs text-destructive">
                  {translateError(form.formState.errors.email.message)}
                </p>
              )}
            </div>

            <div className="flex items-start gap-2 rounded-md border border-border bg-muted/40 p-3 text-xs text-muted-foreground">
              <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
              <span>{t('students.provision.itStaffNote')}</span>
            </div>

            <Button type="submit" disabled={mutation.isPending}>
              {mutation.isPending
                ? t('students.provision.submitting')
                : t('students.provision.submit')}
            </Button>
          </form>
        </CardContent>
      </Card>

      <ConfirmationDialog
        open={pendingPayload !== null}
        onOpenChange={(open) => {
          if (!open && !mutation.isPending) setPendingPayload(null)
        }}
        title={t('students.provision.confirmTitle')}
        description={t('students.provision.confirmDescription', {
          loginId: pendingPayload?.login_id ?? '',
        })}
        confirmLabel={t('students.provision.confirmAction')}
        cancelLabel={t('common.cancel')}
        onConfirm={handleConfirm}
        isPending={mutation.isPending}
      />

      <OneTimeCodeDialog
        result={createdResult}
        mode="provision"
        onClose={() => setCreatedResult(null)}
      />
    </>
  )
}
