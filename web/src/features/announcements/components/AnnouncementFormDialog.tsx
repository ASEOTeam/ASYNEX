import { useEffect, useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { AlertCircle } from 'lucide-react'
import { Button } from '@/components/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogTitle,
} from '@/components/ui/dialog'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import type { AcademicGroupItem } from '@/features/academics/api/academicsApi'
import { applyServerFormErrors } from '@/features/academics/api/formErrorHelper'
import {
  createAnnouncement,
  updateAnnouncement,
  type ManagedAnnouncementItem,
} from '@/features/announcements/api/announcementsApi'
import type { DepartmentItem } from '@/features/departments/api/departmentsApi'

const announcementSchema = z.object({
  department: z.string().min(1, 'announcements.validation.departmentRequired'),
  title: z
    .string()
    .trim()
    .min(1, 'announcements.validation.titleRequired')
    .max(200, 'announcements.validation.titleMax'),
  content: z.string().trim().min(1, 'announcements.validation.contentRequired'),
  target_all_students: z.boolean(),
})

type AnnouncementFormValues = z.infer<typeof announcementSchema>

export function AnnouncementFormDialog({
  open,
  onOpenChange,
  editingAnnouncement,
  departments,
  groups,
  onSaved,
}: {
  open: boolean
  onOpenChange: (open: boolean) => void
  editingAnnouncement: ManagedAnnouncementItem | null
  departments: DepartmentItem[]
  groups: AcademicGroupItem[]
  onSaved: () => void
}) {
  const { t } = useTranslation()
  const queryClient = useQueryClient()
  const isEditing = editingAnnouncement !== null
  const [selectedGroupIds, setSelectedGroupIds] = useState<string[] | null>(null)
  const [formError, setFormError] = useState<string | null>(null)

  const form = useForm<AnnouncementFormValues>({
    resolver: zodResolver(announcementSchema),
    defaultValues: {
      department: '',
      title: '',
      content: '',
      target_all_students: true,
    },
  })

  useEffect(() => {
    if (!open) return
    form.reset(
      editingAnnouncement
        ? {
            department: editingAnnouncement.department,
            title: editingAnnouncement.title,
            content: editingAnnouncement.content,
            target_all_students: editingAnnouncement.target_all_students,
          }
        : {
            department: departments[0]?.id ?? '',
            title: '',
            content: '',
            target_all_students: true,
          },
    )
  }, [open, editingAnnouncement, departments, form])

  const effectiveGroupIds =
    selectedGroupIds !== null
      ? selectedGroupIds
      : editingAnnouncement
        ? editingAnnouncement.academic_groups.map((g) => g.id)
        : []

  const handleOpenChange = (next: boolean) => {
    if (!next) {
      setFormError(null)
      setSelectedGroupIds(null)
    }
    onOpenChange(next)
  }

  const toggleGroup = (gid: string) => {
    setSelectedGroupIds(
      effectiveGroupIds.includes(gid)
        ? effectiveGroupIds.filter((id) => id !== gid)
        : [...effectiveGroupIds, gid],
    )
  }

  const mutation = useMutation({
    mutationFn: (values: AnnouncementFormValues) => {
      const payload = {
        department: values.department,
        title: values.title.trim(),
        content: values.content.trim(),
        target_all_students: values.target_all_students,
        academic_groups: values.target_all_students ? [] : effectiveGroupIds,
      }
      return isEditing
        ? updateAnnouncement(editingAnnouncement.id, payload)
        : createAnnouncement(payload)
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['announcements'] })
      onSaved()
      handleOpenChange(false)
    },
    onError: (err) =>
      applyServerFormErrors(
        err,
        ['department', 'title', 'content'],
        form.setError,
        setFormError,
        t('announcements.errors.forbidden'),
        t('announcements.errors.unexpected'),
      ),
  })

  const targetAll = form.watch('target_all_students')
  const translateErr = (msg?: string) =>
    msg?.startsWith('announcements.') ? t(msg) : msg

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogContent>
        <div className="space-y-4">
          <div>
            <DialogTitle>
              {isEditing
                ? t('announcements.form.editTitle')
                : t('announcements.form.createTitle')}
            </DialogTitle>
            <DialogDescription>
              {t('announcements.form.subtitle')}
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

          <form
            onSubmit={form.handleSubmit((v) => {
              setFormError(null)
              mutation.mutate(v)
            })}
            className="space-y-3"
            noValidate
          >
            {!isEditing && (
              <div className="space-y-1">
                <Label htmlFor="ann-department">
                  {t('announcements.fields.department')} *
                </Label>
                <select
                  id="ann-department"
                  {...form.register('department')}
                  className="flex h-10 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
                >
                  <option value="">
                    {t('announcements.placeholders.selectDepartment')}
                  </option>
                  {departments.map((d) => (
                    <option key={d.id} value={d.id}>
                      {d.code} — {d.name}
                    </option>
                  ))}
                </select>
                {form.formState.errors.department && (
                  <p className="text-xs text-destructive">
                    {translateErr(form.formState.errors.department.message)}
                  </p>
                )}
              </div>
            )}

            <div className="space-y-1">
              <Label htmlFor="ann-title">{t('announcements.fields.title')} *</Label>
              <Input id="ann-title" {...form.register('title')} />
              {form.formState.errors.title && (
                <p className="text-xs text-destructive">
                  {translateErr(form.formState.errors.title.message)}
                </p>
              )}
            </div>

            <div className="space-y-1">
              <Label htmlFor="ann-content">
                {t('announcements.fields.content')} *
              </Label>
              <textarea
                id="ann-content"
                rows={4}
                {...form.register('content')}
                className="flex w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 py-2 text-sm text-[var(--foreground)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500"
              />
              {form.formState.errors.content && (
                <p className="text-xs text-destructive">
                  {translateErr(form.formState.errors.content.message)}
                </p>
              )}
            </div>

            <label className="flex cursor-pointer items-center gap-2 text-xs">
              <input
                type="checkbox"
                {...form.register('target_all_students')}
              />
              <span>{t('announcements.fields.targetAll')}</span>
            </label>

            {!targetAll && groups.length > 0 && (
              <div className="space-y-1">
                <Label>{t('academics.fields.groups')}</Label>
                <div className="max-h-28 space-y-1 overflow-y-auto rounded-md border border-border p-2">
                  {groups.map((g) => (
                    <label
                      key={g.id}
                      className="flex cursor-pointer items-center gap-2 text-xs"
                    >
                      <input
                        type="checkbox"
                        checked={effectiveGroupIds.includes(g.id)}
                        onChange={() => toggleGroup(g.id)}
                      />
                      <span>
                        {g.code} — {g.name}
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
                disabled={mutation.isPending}
              >
                {t('common.cancel')}
              </Button>
              <Button type="submit" disabled={mutation.isPending}>
                {mutation.isPending
                  ? t('staffTeachers.form.saving')
                  : t('staffTeachers.form.saveChanges')}
              </Button>
            </div>
          </form>
        </div>
      </DialogContent>
    </Dialog>
  )
}
