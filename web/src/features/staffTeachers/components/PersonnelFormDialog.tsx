import { useEffect, useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { AlertCircle } from 'lucide-react'
import { ApiError } from '@/api/client'
import type { AuthUser } from '@/api/types'
import { Button } from '@/components/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogTitle,
} from '@/components/ui/dialog'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import {
  createUser,
  updateUser,
  type DepartmentItem,
  type PersonnelUserType,
} from '@/features/staffTeachers/api/staffTeachersApi'

const formSchema = z.object({
  login_id: z
    .string()
    .trim()
    .min(1, 'staffTeachers.validation.loginIdRequired')
    .max(50, 'staffTeachers.validation.loginIdMax'),
  password: z.string().optional(),
  first_name: z
    .string()
    .trim()
    .max(150, 'staffTeachers.validation.firstNameMax')
    .optional(),
  last_name: z
    .string()
    .trim()
    .max(150, 'staffTeachers.validation.lastNameMax')
    .optional(),
  email: z
    .string()
    .trim()
    .max(255, 'staffTeachers.validation.emailMax')
    .refine(
      (val) => val === '' || z.string().email().safeParse(val).success,
      'staffTeachers.validation.emailInvalid',
    )
    .optional(),
})

type FormValues = z.infer<typeof formSchema>

interface PersonnelFormDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  kind: PersonnelUserType
  editingUser: AuthUser | null
  departments: DepartmentItem[]
}

export function PersonnelFormDialog({
  open,
  onOpenChange,
  kind,
  editingUser,
  departments,
}: PersonnelFormDialogProps) {
  const { t } = useTranslation()
  const queryClient = useQueryClient()
  const isEditing = editingUser !== null
  const [selectedDeptIds, setSelectedDeptIds] = useState<string[]>([])
  const [formError, setFormError] = useState<string | null>(null)

  const form = useForm<FormValues>({
    resolver: zodResolver(formSchema),
    defaultValues: {
      login_id: '',
      password: '',
      first_name: '',
      last_name: '',
      email: '',
    },
  })

  useEffect(() => {
    if (!open) return
    if (editingUser) {
      form.reset({
        login_id: editingUser.login_id,
        password: '',
        first_name: editingUser.first_name,
        last_name: editingUser.last_name,
        email: editingUser.email ?? '',
      })
    } else {
      form.reset({
        login_id: '',
        password: '',
        first_name: '',
        last_name: '',
        email: '',
      })
    }
  }, [open, editingUser, form])

  const handleOpenChange = (nextOpen: boolean) => {
    if (!nextOpen) {
      setFormError(null)
      setSelectedDeptIds([])
    }
    onOpenChange(nextOpen)
  }

  const handleApiError = (err: unknown) => {
    if (err instanceof ApiError) {
      if (err.status === 403) {
        setFormError(t('staffTeachers.errors.forbidden'))
        return
      }
      const keys = [
        'login_id',
        'password',
        'first_name',
        'last_name',
        'email',
      ] as const
      let mapped = false
      for (const key of keys) {
        const msgs = err.fieldErrors[key]
        if (msgs && msgs.length > 0) {
          form.setError(key, { type: 'server', message: msgs[0] })
          mapped = true
        }
      }
      if (!mapped || err.fieldErrors.non_field_errors || err.fieldErrors.detail) {
        setFormError(err.message)
      }
      return
    }
    setFormError(t('staffTeachers.errors.unexpected'))
  }

  const createMutation = useMutation({
    mutationFn: createUser,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['personnel'] })
      onOpenChange(false)
    },
    onError: handleApiError,
  })

  const updateMutation = useMutation({
    mutationFn: ({
      id,
      payload,
    }: {
      id: string
      payload: Parameters<typeof updateUser>[1]
    }) => updateUser(id, payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['personnel'] })
      onOpenChange(false)
    },
    onError: handleApiError,
  })

  const isPending = createMutation.isPending || updateMutation.isPending

  const toggleDept = (deptId: string) => {
    setSelectedDeptIds((prev) =>
      prev.includes(deptId)
        ? prev.filter((id) => id !== deptId)
        : [...prev, deptId],
    )
  }

  const onSubmit = form.handleSubmit((values) => {
    setFormError(null)
    if (!isEditing) {
      const pw = values.password ?? ''
      if (pw.length < 8) {
        form.setError('password', {
          type: 'manual',
          message: 'staffTeachers.validation.passwordMin',
        })
        return
      }
      createMutation.mutate({
        login_id: values.login_id.trim(),
        password: pw,
        user_type: kind,
        first_name: values.first_name?.trim() ?? '',
        last_name: values.last_name?.trim() ?? '',
        email: values.email?.trim() || null,
        department_ids: selectedDeptIds,
      })
      return
    }

    updateMutation.mutate({
      id: editingUser.id,
      payload: {
        first_name: values.first_name?.trim() ?? '',
        last_name: values.last_name?.trim() ?? '',
        email: values.email?.trim() || null,
      },
    })
  })

  const translateErr = (msg?: string) =>
    msg?.startsWith('staffTeachers.') ? t(msg) : msg

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogContent>
        <div className="space-y-4">
          <div>
            <DialogTitle>
              {isEditing
                ? t('staffTeachers.form.editTitle')
                : kind === 'staff'
                  ? t('staffTeachers.form.createStaffTitle')
                  : t('staffTeachers.form.createTeacherTitle')}
            </DialogTitle>
            <DialogDescription>
              {isEditing
                ? t('staffTeachers.form.editSubtitle', {
                    loginId: editingUser.login_id,
                  })
                : t('staffTeachers.form.createSubtitle')}
            </DialogDescription>
          </div>

          {formError && (
            <div
              role="alert"
              className="flex items-start gap-2 rounded-md border border-destructive/40 bg-destructive/10 p-3 text-sm text-destructive"
            >
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
              <span>{formError}</span>
            </div>
          )}

          <form onSubmit={onSubmit} className="space-y-3" noValidate>
            {!isEditing && (
              <>
                <div className="space-y-1">
                  <Label htmlFor="personnel-login-id">
                    {t('auth.loginId')} *
                  </Label>
                  <Input
                    id="personnel-login-id"
                    autoComplete="off"
                    {...form.register('login_id')}
                  />
                  {form.formState.errors.login_id && (
                    <p className="text-xs text-destructive">
                      {translateErr(form.formState.errors.login_id.message)}
                    </p>
                  )}
                </div>

                <div className="space-y-1">
                  <Label htmlFor="personnel-password">
                    {t('auth.password')} *
                  </Label>
                  <Input
                    id="personnel-password"
                    type="password"
                    autoComplete="new-password"
                    {...form.register('password')}
                  />
                  {form.formState.errors.password && (
                    <p className="text-xs text-destructive">
                      {translateErr(form.formState.errors.password.message)}
                    </p>
                  )}
                </div>
              </>
            )}

            <div className="grid gap-3 sm:grid-cols-2">
              <div className="space-y-1">
                <Label htmlFor="personnel-first-name">
                  {t('students.fields.firstName')}
                </Label>
                <Input
                  id="personnel-first-name"
                  {...form.register('first_name')}
                />
                {form.formState.errors.first_name && (
                  <p className="text-xs text-destructive">
                    {translateErr(form.formState.errors.first_name.message)}
                  </p>
                )}
              </div>

              <div className="space-y-1">
                <Label htmlFor="personnel-last-name">
                  {t('students.fields.lastName')}
                </Label>
                <Input
                  id="personnel-last-name"
                  {...form.register('last_name')}
                />
                {form.formState.errors.last_name && (
                  <p className="text-xs text-destructive">
                    {translateErr(form.formState.errors.last_name.message)}
                  </p>
                )}
              </div>
            </div>

            <div className="space-y-1">
              <Label htmlFor="personnel-email">{t('students.fields.email')}</Label>
              <Input
                id="personnel-email"
                type="email"
                {...form.register('email')}
              />
              {form.formState.errors.email && (
                <p className="text-xs text-destructive">
                  {translateErr(form.formState.errors.email.message)}
                </p>
              )}
            </div>

            {!isEditing && departments.length > 0 && (
              <div className="space-y-1.5">
                <Label>{t('staffTeachers.form.departmentsLabel')}</Label>
                <div className="max-h-32 space-y-1 overflow-y-auto rounded-md border border-border p-2">
                  {departments.map((dept) => (
                    <label
                      key={dept.id}
                      className="flex cursor-pointer items-center gap-2 text-xs"
                    >
                      <input
                        type="checkbox"
                        checked={selectedDeptIds.includes(dept.id)}
                        onChange={() => toggleDept(dept.id)}
                      />
                      <span>
                        {dept.code} — {dept.name}
                      </span>
                    </label>
                  ))}
                </div>
              </div>
            )}

            <div className="flex justify-end gap-2 pt-2">
              <Button
                type="button"
                variant="outline"
                onClick={() => onOpenChange(false)}
                disabled={isPending}
              >
                {t('common.cancel')}
              </Button>
              <Button type="submit" disabled={isPending}>
                {isPending
                  ? t('staffTeachers.form.saving')
                  : isEditing
                    ? t('staffTeachers.form.saveChanges')
                    : t('staffTeachers.form.createAction')}
              </Button>
            </div>
          </form>
        </div>
      </DialogContent>
    </Dialog>
  )
}
