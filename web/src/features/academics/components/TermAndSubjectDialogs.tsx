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
  createAcademicTerm,
  createSubject,
  updateAcademicTerm,
  updateSubject,
  type AcademicTermItem,
  type SubjectItem,
} from '@/features/academics/api/academicsApi'
import { applyServerFormErrors } from '@/features/academics/api/formErrorHelper'

const termSchema = z
  .object({
    name: z.string().trim().min(1, 'academics.validation.nameRequired'),
    start_date: z.string().min(1, 'academics.validation.startDateRequired'),
    end_date: z.string().min(1, 'academics.validation.endDateRequired'),
  })
  .refine((d) => !d.start_date || !d.end_date || d.end_date >= d.start_date, {
    message: 'academics.validation.endBeforeStart',
    path: ['end_date'],
  })

type TermValues = z.infer<typeof termSchema>

export function TermFormDialog({
  open,
  onOpenChange,
  editingTerm,
  onSaved,
}: {
  open: boolean
  onOpenChange: (open: boolean) => void
  editingTerm: AcademicTermItem | null
  onSaved: () => void
}) {
  const { t } = useTranslation()
  const queryClient = useQueryClient()
  const isEditing = editingTerm !== null
  const [formError, setFormError] = useState<string | null>(null)

  const form = useForm<TermValues>({
    resolver: zodResolver(termSchema),
    defaultValues: { name: '', start_date: '', end_date: '' },
  })

  useEffect(() => {
    if (!open) return
    form.reset(
      editingTerm
        ? {
            name: editingTerm.name,
            start_date: editingTerm.start_date,
            end_date: editingTerm.end_date,
          }
        : { name: '', start_date: '', end_date: '' },
    )
  }, [open, editingTerm, form])

  const handleOpenChange = (next: boolean) => {
    if (!next) setFormError(null)
    onOpenChange(next)
  }

  const mutation = useMutation({
    mutationFn: (values: TermValues) =>
      isEditing
        ? updateAcademicTerm(editingTerm.id, values)
        : createAcademicTerm(values),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['academics'] })
      onSaved()
      handleOpenChange(false)
    },
    onError: (err) =>
      applyServerFormErrors(
        err,
        ['name', 'start_date', 'end_date'],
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
                ? t('academics.terms.editTitle')
                : t('academics.terms.createTitle')}
            </DialogTitle>
            <DialogDescription>
              {t('academics.terms.formSubtitle')}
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
              <Label htmlFor="term-name">{t('academics.fields.name')} *</Label>
              <Input id="term-name" placeholder="Fall 2026" {...form.register('name')} />
              {form.formState.errors.name && (
                <p className="text-xs text-destructive">
                  {translateErr(form.formState.errors.name.message)}
                </p>
              )}
            </div>
            <div className="grid gap-3 sm:grid-cols-2">
              <div className="space-y-1">
                <Label htmlFor="term-start">{t('academics.fields.startDate')} *</Label>
                <Input id="term-start" type="date" {...form.register('start_date')} />
                {form.formState.errors.start_date && (
                  <p className="text-xs text-destructive">
                    {translateErr(form.formState.errors.start_date.message)}
                  </p>
                )}
              </div>
              <div className="space-y-1">
                <Label htmlFor="term-end">{t('academics.fields.endDate')} *</Label>
                <Input id="term-end" type="date" {...form.register('end_date')} />
                {form.formState.errors.end_date && (
                  <p className="text-xs text-destructive">
                    {translateErr(form.formState.errors.end_date.message)}
                  </p>
                )}
              </div>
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

const subjectSchema = z.object({
  code: z.string().trim().min(1, 'academics.validation.codeRequired'),
  name: z.string().trim().min(1, 'academics.validation.nameRequired'),
  credits: z.coerce
    .number()
    .int()
    .min(1, 'academics.validation.creditsMin')
    .max(30, 'academics.validation.creditsMax'),
})

type SubjectValues = z.infer<typeof subjectSchema>

export function SubjectFormDialog({
  open,
  onOpenChange,
  editingSubject,
  onSaved,
}: {
  open: boolean
  onOpenChange: (open: boolean) => void
  editingSubject: SubjectItem | null
  onSaved: () => void
}) {
  const { t } = useTranslation()
  const queryClient = useQueryClient()
  const isEditing = editingSubject !== null
  const [formError, setFormError] = useState<string | null>(null)

  const form = useForm<SubjectValues>({
    resolver: zodResolver(subjectSchema),
    defaultValues: { code: '', name: '', credits: 3 },
  })

  useEffect(() => {
    if (!open) return
    form.reset(
      editingSubject
        ? {
            code: editingSubject.code,
            name: editingSubject.name,
            credits: editingSubject.credits,
          }
        : { code: '', name: '', credits: 3 },
    )
  }, [open, editingSubject, form])

  const handleOpenChange = (next: boolean) => {
    if (!next) setFormError(null)
    onOpenChange(next)
  }

  const mutation = useMutation({
    mutationFn: (values: SubjectValues) =>
      isEditing
        ? updateSubject(editingSubject.id, {
            code: values.code.trim().toUpperCase(),
            name: values.name.trim(),
            credits: values.credits,
          })
        : createSubject({
            code: values.code.trim().toUpperCase(),
            name: values.name.trim(),
            credits: values.credits,
          }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['academics'] })
      onSaved()
      handleOpenChange(false)
    },
    onError: (err) =>
      applyServerFormErrors(
        err,
        ['code', 'name', 'credits'],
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
                ? t('academics.subjects.editTitle')
                : t('academics.subjects.createTitle')}
            </DialogTitle>
            <DialogDescription>
              {t('academics.subjects.formSubtitle')}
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
            <div className="grid gap-3 sm:grid-cols-2">
              <div className="space-y-1">
                <Label htmlFor="subject-code">{t('academics.fields.code')} *</Label>
                <Input id="subject-code" placeholder="CS101" {...form.register('code')} />
                {form.formState.errors.code && (
                  <p className="text-xs text-destructive">
                    {translateErr(form.formState.errors.code.message)}
                  </p>
                )}
              </div>
              <div className="space-y-1">
                <Label htmlFor="subject-credits">{t('academics.fields.credits')} *</Label>
                <Input
                  id="subject-credits"
                  type="number"
                  min={1}
                  max={30}
                  {...form.register('credits')}
                />
                {form.formState.errors.credits && (
                  <p className="text-xs text-destructive">
                    {translateErr(form.formState.errors.credits.message)}
                  </p>
                )}
              </div>
            </div>
            <div className="space-y-1">
              <Label htmlFor="subject-name">{t('academics.fields.name')} *</Label>
              <Input
                id="subject-name"
                placeholder="Algorithms"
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
