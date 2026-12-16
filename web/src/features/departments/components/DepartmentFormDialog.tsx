import { useEffect, useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { AlertCircle } from 'lucide-react'
import { ApiError } from '@/api/client'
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
  createDepartment,
  updateDepartment,
  type DepartmentItem,
} from '@/features/departments/api/departmentsApi'

const deptSchema = z.object({
  code: z
    .string()
    .trim()
    .min(1, 'departments.validation.codeRequired')
    .max(32, 'departments.validation.codeMax'),
  name: z
    .string()
    .trim()
    .min(1, 'departments.validation.nameRequired')
    .max(200, 'departments.validation.nameMax'),
})

type DeptFormValues = z.infer<typeof deptSchema>

interface DepartmentFormDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  editingDepartment: DepartmentItem | null
}

export function DepartmentFormDialog({
  open,
  onOpenChange,
  editingDepartment,
}: DepartmentFormDialogProps) {
  const { t } = useTranslation()
  const queryClient = useQueryClient()
  const isEditing = editingDepartment !== null
  const [formError, setFormError] = useState<string | null>(null)

  const form = useForm<DeptFormValues>({
    resolver: zodResolver(deptSchema),
    defaultValues: { code: '', name: '' },
  })

  useEffect(() => {
    if (!open) return
    if (editingDepartment) {
      form.reset({
        code: editingDepartment.code,
        name: editingDepartment.name,
      })
    } else {
      form.reset({ code: '', name: '' })
    }
  }, [open, editingDepartment, form])

  const handleOpenChange = (nextOpen: boolean) => {
    if (!nextOpen) {
      setFormError(null)
    }
    onOpenChange(nextOpen)
  }

  const handleApiError = (err: unknown) => {
    if (err instanceof ApiError) {
      if (err.status === 403) {
        setFormError(t('departments.errors.forbidden'))
        return
      }
      let mapped = false
      for (const key of ['code', 'name'] as const) {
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
    setFormError(t('departments.errors.unexpected'))
  }

  const createMutation = useMutation({
    mutationFn: createDepartment,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['departments'] })
      handleOpenChange(false)
    },
    onError: handleApiError,
  })

  const updateMutation = useMutation({
    mutationFn: ({
      id,
      payload,
    }: {
      id: string
      payload: { code: string; name: string }
    }) => updateDepartment(id, payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['departments'] })
      handleOpenChange(false)
    },
    onError: handleApiError,
  })

  const isPending = createMutation.isPending || updateMutation.isPending

  const onSubmit = form.handleSubmit((values) => {
    setFormError(null)
    const payload = {
      code: values.code.trim().toUpperCase(),
      name: values.name.trim(),
    }
    if (isEditing) {
      updateMutation.mutate({ id: editingDepartment.id, payload })
    } else {
      createMutation.mutate(payload)
    }
  })

  const translateErr = (msg?: string) =>
    msg?.startsWith('departments.') ? t(msg) : msg

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogContent>
        <div className="space-y-4">
          <div>
            <DialogTitle>
              {isEditing
                ? t('departments.form.editTitle')
                : t('departments.form.createTitle')}
            </DialogTitle>
            <DialogDescription>
              {isEditing
                ? t('departments.form.editSubtitle', {
                    code: editingDepartment.code,
                  })
                : t('departments.form.createSubtitle')}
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
            <div className="space-y-1">
              <Label htmlFor="dept-code">{t('departments.fields.code')} *</Label>
              <Input
                id="dept-code"
                placeholder="CS"
                {...form.register('code')}
              />
              {form.formState.errors.code && (
                <p className="text-xs text-destructive">
                  {translateErr(form.formState.errors.code.message)}
                </p>
              )}
            </div>

            <div className="space-y-1">
              <Label htmlFor="dept-name">{t('departments.fields.name')} *</Label>
              <Input
                id="dept-name"
                placeholder="Computer Science"
                {...form.register('name')}
              />
              {form.formState.errors.name && (
                <p className="text-xs text-destructive">
                  {translateErr(form.formState.errors.name.message)}
                </p>
              )}
            </div>

            <div className="flex justify-end gap-2 pt-2">
              <Button
                type="button"
                variant="outline"
                onClick={() => handleOpenChange(false)}
                disabled={isPending}
              >
                {t('common.cancel')}
              </Button>
              <Button type="submit" disabled={isPending}>
                {isPending
                  ? t('staffTeachers.form.saving')
                  : isEditing
                    ? t('staffTeachers.form.saveChanges')
                    : t('departments.form.createAction')}
              </Button>
            </div>
          </form>
        </div>
      </DialogContent>
    </Dialog>
  )
}
