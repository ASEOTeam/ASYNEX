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
import {
  createAcademicGroup,
  createCourseOffering,
  updateAcademicGroup,
  updateCourseOffering,
  type AcademicGroupItem,
  type AcademicTermItem,
  type CourseOfferingItem,
  type SubjectItem,
} from '@/features/academics/api/academicsApi'
import { applyServerFormErrors } from '@/features/academics/api/formErrorHelper'

const groupSchema = z.object({
  code: z.string().trim().min(1, 'academics.validation.codeRequired'),
  name: z.string().trim().min(1, 'academics.validation.nameRequired'),
  academic_term: z.string().min(1, 'academics.validation.termRequired'),
})

type GroupValues = z.infer<typeof groupSchema>

export function GroupFormDialog({
  open,
  onOpenChange,
  editingGroup,
  terms,
  onSaved,
}: {
  open: boolean
  onOpenChange: (open: boolean) => void
  editingGroup: AcademicGroupItem | null
  terms: AcademicTermItem[]
  onSaved: () => void
}) {
  const { t } = useTranslation()
  const queryClient = useQueryClient()
  const isEditing = editingGroup !== null
  const [formError, setFormError] = useState<string | null>(null)

  const form = useForm<GroupValues>({
    resolver: zodResolver(groupSchema),
    defaultValues: { code: '', name: '', academic_term: '' },
  })

  useEffect(() => {
    if (!open) return
    form.reset(
      editingGroup
        ? {
            code: editingGroup.code,
            name: editingGroup.name,
            academic_term: editingGroup.academic_term,
          }
        : { code: '', name: '', academic_term: '' },
    )
  }, [open, editingGroup, form])

  const handleOpenChange = (next: boolean) => {
    if (!next) setFormError(null)
    onOpenChange(next)
  }

  const mutation = useMutation({
    mutationFn: (values: GroupValues) => {
      const payload = {
        code: values.code.trim().toUpperCase(),
        name: values.name.trim(),
        academic_term: values.academic_term,
      }
      return isEditing
        ? updateAcademicGroup(editingGroup.id, payload)
        : createAcademicGroup(payload)
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['academics'] })
      onSaved()
      handleOpenChange(false)
    },
    onError: (err) =>
      applyServerFormErrors(
        err,
        ['code', 'name', 'academic_term'],
        form.setError,
        setFormError,
        t('academics.errors.forbidden'),
        t('academics.errors.unexpected'),
      ),
  })

  const translateErr = (msg?: string) =>
    msg?.startsWith('academics.') ? t(msg) : msg

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogContent>
        <div className="space-y-4">
          <div>
            <DialogTitle>
              {isEditing
                ? t('academics.groups.editTitle')
                : t('academics.groups.createTitle')}
            </DialogTitle>
            <DialogDescription>
              {t('academics.groups.formSubtitle')}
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
            <div className="space-y-1">
              <Label htmlFor="group-code">{t('academics.fields.code')} *</Label>
              <Input id="group-code" placeholder="SE-101" {...form.register('code')} />
              {form.formState.errors.code && (
                <p className="text-xs text-destructive">
                  {translateErr(form.formState.errors.code.message)}
                </p>
              )}
            </div>
            <div className="space-y-1">
              <Label htmlFor="group-name">{t('academics.fields.name')} *</Label>
              <Input
                id="group-name"
                placeholder="Software Engineering 101"
                {...form.register('name')}
              />
              {form.formState.errors.name && (
                <p className="text-xs text-destructive">
                  {translateErr(form.formState.errors.name.message)}
                </p>
              )}
            </div>
            <div className="space-y-1">
              <Label htmlFor="group-term">{t('academics.fields.term')} *</Label>
              <select
                id="group-term"
                {...form.register('academic_term')}
                className="flex h-10 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
              >
                <option value="">{t('academics.placeholders.selectTerm')}</option>
                {terms.map((term) => (
                  <option key={term.id} value={term.id}>
                    {term.name}
                  </option>
                ))}
              </select>
              {form.formState.errors.academic_term && (
                <p className="text-xs text-destructive">
                  {translateErr(form.formState.errors.academic_term.message)}
                </p>
              )}
            </div>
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

const offeringSchema = z.object({
  code: z.string().trim().min(1, 'academics.validation.codeRequired'),
  subject: z.string().min(1, 'academics.validation.subjectRequired'),
  academic_term: z.string().min(1, 'academics.validation.termRequired'),
})

type OfferingValues = z.infer<typeof offeringSchema>

export function OfferingFormDialog({
  open,
  onOpenChange,
  editingOffering,
  terms,
  subjects,
  groups,
  onSaved,
}: {
  open: boolean
  onOpenChange: (open: boolean) => void
  editingOffering: CourseOfferingItem | null
  terms: AcademicTermItem[]
  subjects: SubjectItem[]
  groups: AcademicGroupItem[]
  onSaved: () => void
}) {
  const { t } = useTranslation()
  const queryClient = useQueryClient()
  const isEditing = editingOffering !== null
  const [selectedGroupIds, setSelectedGroupIds] = useState<string[] | null>(null)
  const [formError, setFormError] = useState<string | null>(null)

  const form = useForm<OfferingValues>({
    resolver: zodResolver(offeringSchema),
    defaultValues: { code: '', subject: '', academic_term: '' },
  })

  useEffect(() => {
    if (!open) return
    form.reset(
      editingOffering
        ? {
            code: editingOffering.code,
            subject: editingOffering.subject,
            academic_term: editingOffering.academic_term,
          }
        : { code: '', subject: '', academic_term: '' },
    )
  }, [open, editingOffering, form])

  const effectiveGroupIds =
    selectedGroupIds !== null
      ? selectedGroupIds
      : editingOffering
        ? editingOffering.academic_groups.map((g) => g.id)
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
    mutationFn: (values: OfferingValues) => {
      const payload = {
        code: values.code.trim().toUpperCase(),
        subject: values.subject,
        academic_term: values.academic_term,
        academic_group_ids: effectiveGroupIds,
      }
      return isEditing
        ? updateCourseOffering(editingOffering.id, payload)
        : createCourseOffering(payload)
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['academics'] })
      onSaved()
      handleOpenChange(false)
    },
    onError: (err) =>
      applyServerFormErrors(
        err,
        ['code', 'subject', 'academic_term'],
        form.setError,
        setFormError,
        t('academics.errors.forbidden'),
        t('academics.errors.unexpected'),
      ),
  })

  const translateErr = (msg?: string) =>
    msg?.startsWith('academics.') ? t(msg) : msg

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogContent>
        <div className="space-y-4">
          <div>
            <DialogTitle>
              {isEditing
                ? t('academics.offerings.editTitle')
                : t('academics.offerings.createTitle')}
            </DialogTitle>
            <DialogDescription>
              {t('academics.offerings.formSubtitle')}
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
            <div className="space-y-1">
              <Label htmlFor="offering-code">{t('academics.fields.code')} *</Label>
              <Input
                id="offering-code"
                placeholder="CS101-F26"
                {...form.register('code')}
              />
              {form.formState.errors.code && (
                <p className="text-xs text-destructive">
                  {translateErr(form.formState.errors.code.message)}
                </p>
              )}
            </div>
            <div className="grid gap-3 sm:grid-cols-2">
              <div className="space-y-1">
                <Label htmlFor="offering-subject">
                  {t('academics.fields.subject')} *
                </Label>
                <select
                  id="offering-subject"
                  {...form.register('subject')}
                  className="flex h-10 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
                >
                  <option value="">{t('academics.placeholders.selectSubject')}</option>
                  {subjects.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.code} — {s.name}
                    </option>
                  ))}
                </select>
                {form.formState.errors.subject && (
                  <p className="text-xs text-destructive">
                    {translateErr(form.formState.errors.subject.message)}
                  </p>
                )}
              </div>
              <div className="space-y-1">
                <Label htmlFor="offering-term">{t('academics.fields.term')} *</Label>
                <select
                  id="offering-term"
                  {...form.register('academic_term')}
                  className="flex h-10 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
                >
                  <option value="">{t('academics.placeholders.selectTerm')}</option>
                  {terms.map((term) => (
                    <option key={term.id} value={term.id}>
                      {term.name}
                    </option>
                  ))}
                </select>
                {form.formState.errors.academic_term && (
                  <p className="text-xs text-destructive">
                    {translateErr(form.formState.errors.academic_term.message)}
                  </p>
                )}
              </div>
            </div>
            {groups.length > 0 && (
              <div className="space-y-1.5">
                <Label>{t('academics.fields.groups')}</Label>
                <div className="max-h-32 space-y-1 overflow-y-auto rounded-md border border-border p-2">
                  {groups.map((grp) => (
                    <label
                      key={grp.id}
                      className="flex cursor-pointer items-center gap-2 text-xs"
                    >
                      <input
                        type="checkbox"
                        checked={effectiveGroupIds.includes(grp.id)}
                        onChange={() => toggleGroup(grp.id)}
                      />
                      <span>
                        {grp.code} — {grp.name}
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
