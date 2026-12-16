import { useEffect, useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { AlertCircle } from 'lucide-react'
import type { AuthUser } from '@/api/types'
import { Button } from '@/components/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogTitle,
} from '@/components/ui/dialog'
import { Label } from '@/components/ui/label'
import type {
  AcademicGroupItem,
  CourseOfferingItem,
} from '@/features/academics/api/academicsApi'
import { applyServerFormErrors } from '@/features/academics/api/formErrorHelper'
import {
  createLessonRule,
  updateLessonRule,
  type BellScheduleItem,
  type RoomItem,
  type WeeklyLessonRuleItem,
} from '@/features/timetable/api/timetableApi'

const ruleSchema = z.object({
  course_offering: z.string().min(1, 'timetable.validation.offeringRequired'),
  room: z.string().min(1, 'timetable.validation.roomRequired'),
  period: z.string().min(1, 'timetable.validation.periodRequired'),
  weekday: z.coerce.number().int().min(1).max(7),
})

type RuleValues = z.infer<typeof ruleSchema>

export function LessonRuleFormDialog({
  open,
  onOpenChange,
  editingRule,
  offerings,
  rooms,
  schedules,
  groups,
  teachers,
  onSaved,
}: {
  open: boolean
  onOpenChange: (open: boolean) => void
  editingRule: WeeklyLessonRuleItem | null
  offerings: CourseOfferingItem[]
  rooms: RoomItem[]
  schedules: BellScheduleItem[]
  groups: AcademicGroupItem[]
  teachers: AuthUser[]
  onSaved: () => void
}) {
  const { t } = useTranslation()
  const queryClient = useQueryClient()
  const isEditing = editingRule !== null
  const [selectedGroups, setSelectedGroups] = useState<string[] | null>(null)
  const [selectedTeachers, setSelectedTeachers] = useState<string[] | null>(null)
  const [formError, setFormError] = useState<string | null>(null)

  const form = useForm<RuleValues>({
    resolver: zodResolver(ruleSchema),
    defaultValues: { course_offering: '', room: '', period: '', weekday: 1 },
  })

  useEffect(() => {
    if (!open) return
    form.reset(
      editingRule
        ? {
            course_offering: editingRule.course_offering,
            room: editingRule.room,
            period: editingRule.period,
            weekday: editingRule.weekday,
          }
        : { course_offering: '', room: '', period: '', weekday: 1 },
    )
  }, [open, editingRule, form])

  const effectiveGroups =
    selectedGroups !== null
      ? selectedGroups
      : editingRule
        ? editingRule.academic_groups.map((g) => g.id)
        : []

  const effectiveTeachers =
    selectedTeachers !== null
      ? selectedTeachers
      : editingRule
        ? editingRule.teachers.map((tc) => tc.id)
        : []

  const handleOpenChange = (next: boolean) => {
    if (!next) {
      setFormError(null)
      setSelectedGroups(null)
      setSelectedTeachers(null)
    }
    onOpenChange(next)
  }

  const allPeriods = schedules.flatMap((s) =>
    s.periods.map((p) => ({
      ...p,
      scheduleName: s.name,
    })),
  )

  const mutation = useMutation({
    mutationFn: (values: RuleValues) => {
      const payload = {
        course_offering: values.course_offering,
        room: values.room,
        period: values.period,
        weekday: values.weekday,
        academic_group_ids: effectiveGroups,
        teacher_ids: effectiveTeachers,
      }
      return isEditing
        ? updateLessonRule(editingRule.id, payload)
        : createLessonRule(payload)
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['timetable'] })
      onSaved()
      handleOpenChange(false)
    },
    onError: (err) =>
      applyServerFormErrors(
        err,
        ['course_offering', 'room', 'period', 'weekday'],
        form.setError,
        setFormError,
        t('timetable.errors.forbidden'),
        t('timetable.errors.unexpected'),
      ),
  })

  const toggleId = (
    id: string,
    current: string[],
    setter: (ids: string[]) => void,
  ) => {
    setter(
      current.includes(id) ? current.filter((x) => x !== id) : [...current, id],
    )
  }

  const translateErr = (msg?: string) =>
    msg?.startsWith('timetable.') ? t(msg) : msg

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogContent>
        <div className="space-y-4">
          <div>
            <DialogTitle>
              {isEditing
                ? t('timetable.rules.editTitle')
                : t('timetable.rules.createTitle')}
            </DialogTitle>
            <DialogDescription>
              {t('timetable.rules.formSubtitle')}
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
                <Label htmlFor="rule-offering">
                  {t('academics.fields.offering')} *
                </Label>
                <select
                  id="rule-offering"
                  {...form.register('course_offering')}
                  className="flex h-10 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
                >
                  <option value="">
                    {t('academics.placeholders.selectOffering')}
                  </option>
                  {offerings.map((o) => (
                    <option key={o.id} value={o.id}>
                      {o.code} ({o.subject_code})
                    </option>
                  ))}
                </select>
                {form.formState.errors.course_offering && (
                  <p className="text-xs text-destructive">
                    {translateErr(form.formState.errors.course_offering.message)}
                  </p>
                )}
              </div>

              <div className="space-y-1">
                <Label htmlFor="rule-room">{t('timetable.fields.room')} *</Label>
                <select
                  id="rule-room"
                  {...form.register('room')}
                  className="flex h-10 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
                >
                  <option value="">{t('timetable.placeholders.selectRoom')}</option>
                  {rooms.map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.code} — {r.name}
                    </option>
                  ))}
                </select>
                {form.formState.errors.room && (
                  <p className="text-xs text-destructive">
                    {translateErr(form.formState.errors.room.message)}
                  </p>
                )}
              </div>
            </div>

            <div className="grid gap-3 sm:grid-cols-2">
              <div className="space-y-1">
                <Label htmlFor="rule-weekday">
                  {t('timetable.fields.weekday')} *
                </Label>
                <select
                  id="rule-weekday"
                  {...form.register('weekday')}
                  className="flex h-10 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
                >
                  {[1, 2, 3, 4, 5, 6].map((d) => (
                    <option key={d} value={d}>
                      {t(`timetable.weekdays.${d}`)}
                    </option>
                  ))}
                </select>
              </div>

              <div className="space-y-1">
                <Label htmlFor="rule-period">
                  {t('timetable.fields.period')} *
                </Label>
                <select
                  id="rule-period"
                  {...form.register('period')}
                  className="flex h-10 w-full rounded-lg border border-[var(--border)] bg-[var(--card)] px-3 text-sm"
                >
                  <option value="">
                    {t('timetable.placeholders.selectPeriod')}
                  </option>
                  {allPeriods.map((p) => (
                    <option key={p.id} value={p.id}>
                      #{p.period_number} ({p.start_time.slice(0, 5)}–
                      {p.end_time.slice(0, 5)}) — {p.scheduleName}
                    </option>
                  ))}
                </select>
                {form.formState.errors.period && (
                  <p className="text-xs text-destructive">
                    {translateErr(form.formState.errors.period.message)}
                  </p>
                )}
              </div>
            </div>

            {groups.length > 0 && (
              <div className="space-y-1">
                <Label>{t('academics.fields.groups')}</Label>
                <div className="max-h-24 space-y-1 overflow-y-auto rounded-md border border-border p-2">
                  {groups.map((g) => (
                    <label
                      key={g.id}
                      className="flex cursor-pointer items-center gap-2 text-xs"
                    >
                      <input
                        type="checkbox"
                        checked={effectiveGroups.includes(g.id)}
                        onChange={() =>
                          toggleId(g.id, effectiveGroups, setSelectedGroups)
                        }
                      />
                      <span>
                        {g.code} — {g.name}
                      </span>
                    </label>
                  ))}
                </div>
              </div>
            )}

            {teachers.length > 0 && (
              <div className="space-y-1">
                <Label>{t('timetable.fields.teachers')}</Label>
                <div className="max-h-24 space-y-1 overflow-y-auto rounded-md border border-border p-2">
                  {teachers.map((tc) => (
                    <label
                      key={tc.id}
                      className="flex cursor-pointer items-center gap-2 text-xs"
                    >
                      <input
                        type="checkbox"
                        checked={effectiveTeachers.includes(tc.id)}
                        onChange={() =>
                          toggleId(tc.id, effectiveTeachers, setSelectedTeachers)
                        }
                      />
                      <span className="font-mono">{tc.login_id}</span>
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
