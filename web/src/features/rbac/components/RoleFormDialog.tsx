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
  createRole,
  updateRole,
  type PermissionItem,
  type RoleItem,
  type RoleScope,
} from '@/features/rbac/api/rbacApi'

const roleSchema = z.object({
  code: z
    .string()
    .trim()
    .min(1, 'rbac.validation.codeRequired')
    .max(64, 'rbac.validation.codeMax'),
  name: z
    .string()
    .trim()
    .min(1, 'rbac.validation.nameRequired')
    .max(150, 'rbac.validation.nameMax'),
  description: z.string().optional(),
  scope: z.enum(['any', 'global', 'department']),
})

type RoleFormValues = z.infer<typeof roleSchema>

interface RoleFormDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  editingRole: RoleItem | null
  permissions: PermissionItem[]
}

export function RoleFormDialog({
  open,
  onOpenChange,
  editingRole,
  permissions,
}: RoleFormDialogProps) {
  const { t } = useTranslation()
  const queryClient = useQueryClient()
  const isEditing = editingRole !== null
  const [selectedCodes, setSelectedCodes] = useState<string[]>([])
  const [formError, setFormError] = useState<string | null>(null)

  const form = useForm<RoleFormValues>({
    resolver: zodResolver(roleSchema),
    defaultValues: { code: '', name: '', description: '', scope: 'any' },
  })

  useEffect(() => {
    if (!open) return
    if (editingRole) {
      form.reset({
        code: editingRole.code,
        name: editingRole.name,
        description: editingRole.description,
        scope: editingRole.scope,
      })
    } else {
      form.reset({ code: '', name: '', description: '', scope: 'any' })
    }
  }, [open, editingRole, form])

  const effectiveSelectedCodes =
    selectedCodes.length > 0 || !isEditing
      ? selectedCodes
      : editingRole.permission_codes

  const handleOpenChange = (nextOpen: boolean) => {
    if (!nextOpen) {
      setFormError(null)
      setSelectedCodes([])
    }
    onOpenChange(nextOpen)
  }

  const handleApiError = (err: unknown) => {
    if (err instanceof ApiError) {
      if (err.status === 403) {
        setFormError(t('rbac.errors.forbidden'))
        return
      }
      let mapped = false
      for (const key of ['code', 'name', 'scope'] as const) {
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
    setFormError(t('rbac.errors.unexpected'))
  }

  const createMutation = useMutation({
    mutationFn: createRole,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['rbac'] })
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
      payload: Parameters<typeof updateRole>[1]
    }) => updateRole(id, payload),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['rbac'] })
      handleOpenChange(false)
    },
    onError: handleApiError,
  })

  const isPending = createMutation.isPending || updateMutation.isPending

  const togglePermission = (code: string) => {
    const base =
      selectedCodes.length > 0 || !isEditing
        ? selectedCodes
        : editingRole.permission_codes
    setSelectedCodes(
      base.includes(code) ? base.filter((c) => c !== code) : [...base, code],
    )
  }

  const onSubmit = form.handleSubmit((values) => {
    setFormError(null)
    const payload = {
      code: values.code.trim().toUpperCase(),
      name: values.name.trim(),
      description: values.description?.trim() ?? '',
      scope: values.scope as RoleScope,
      permission_codes: effectiveSelectedCodes,
    }
    if (isEditing) {
      updateMutation.mutate({ id: editingRole.id, payload })
    } else {
      createMutation.mutate(payload)
    }
  })

  const translateErr = (msg?: string) =>
    msg?.startsWith('rbac.') ? t(msg) : msg

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogContent>
        <div className="space-y-4">
          <div>
            <DialogTitle>
              {isEditing ? t('rbac.form.editTitle') : t('rbac.form.createTitle')}
            </DialogTitle>
            <DialogDescription>
              {isEditing
                ? t('rbac.form.editSubtitle', { code: editingRole.code })
                : t('rbac.form.createSubtitle')}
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
            <div className="grid gap-3 sm:grid-cols-2">
              <div className="space-y-1">
                <Label htmlFor="role-code">{t('rbac.fields.code')} *</Label>
                <Input
                  id="role-code"
                  placeholder="DEPT_PUBLISHER"
                  {...form.register('code')}
                />
                {form.formState.errors.code && (
                  <p className="text-xs text-destructive">
                    {translateErr(form.formState.errors.code.message)}
                  </p>
                )}
              </div>

              <div className="space-y-1">
                <Label htmlFor="role-scope">{t('rbac.fields.scope')}</Label>
                <select
                  id="role-scope"
                  {...form.register('scope')}
                  className="flex h-10 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
                >
                  <option value="any">{t('rbac.scopes.any')}</option>
                  <option value="global">{t('rbac.scopes.global')}</option>
                  <option value="department">
                    {t('rbac.scopes.department')}
                  </option>
                </select>
              </div>
            </div>

            <div className="space-y-1">
              <Label htmlFor="role-name">{t('rbac.fields.name')} *</Label>
              <Input
                id="role-name"
                placeholder="Department Publisher"
                {...form.register('name')}
              />
              {form.formState.errors.name && (
                <p className="text-xs text-destructive">
                  {translateErr(form.formState.errors.name.message)}
                </p>
              )}
            </div>

            <div className="space-y-1">
              <Label htmlFor="role-description">
                {t('rbac.fields.description')}
              </Label>
              <Input
                id="role-description"
                {...form.register('description')}
              />
            </div>

            {permissions.length > 0 && (
              <div className="space-y-1.5">
                <Label>{t('rbac.fields.permissions')}</Label>
                <div className="max-h-36 space-y-1 overflow-y-auto rounded-md border border-border p-2">
                  {permissions.map((perm) => (
                    <label
                      key={perm.id}
                      className="flex cursor-pointer items-center gap-2 text-xs"
                    >
                      <input
                        type="checkbox"
                        checked={effectiveSelectedCodes.includes(perm.code)}
                        onChange={() => togglePermission(perm.code)}
                      />
                      <span className="font-mono">{perm.code}</span>
                      <span className="text-muted-foreground">
                        ({perm.name})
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
                    : t('rbac.form.createAction')}
              </Button>
            </div>
          </form>
        </div>
      </DialogContent>
    </Dialog>
  )
}
