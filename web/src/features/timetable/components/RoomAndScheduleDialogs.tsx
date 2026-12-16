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
import { applyServerFormErrors } from '@/features/academics/api/formErrorHelper'
import {
  createBellSchedule,
  createRoom,
  updateRoom,
  type RoomItem,
} from '@/features/timetable/api/timetableApi'

const roomSchema = z.object({
  code: z.string().trim().min(1, 'timetable.validation.codeRequired'),
  name: z.string().trim().min(1, 'timetable.validation.nameRequired'),
  building: z.string().trim().optional(),
  capacity: z.coerce
    .number()
    .int()
    .min(1, 'timetable.validation.capacityMin'),
})

type RoomValues = z.infer<typeof roomSchema>

export function RoomFormDialog({
  open,
  onOpenChange,
  editingRoom,
  onSaved,
}: {
  open: boolean
  onOpenChange: (open: boolean) => void
  editingRoom: RoomItem | null
  onSaved: () => void
}) {
  const { t } = useTranslation()
  const queryClient = useQueryClient()
  const isEditing = editingRoom !== null
  const [formError, setFormError] = useState<string | null>(null)

  const form = useForm<RoomValues>({
    resolver: zodResolver(roomSchema),
    defaultValues: { code: '', name: '', building: '', capacity: 30 },
  })

  useEffect(() => {
    if (!open) return
    form.reset(
      editingRoom
        ? {
            code: editingRoom.code,
            name: editingRoom.name,
            building: editingRoom.building,
            capacity: editingRoom.capacity,
          }
        : { code: '', name: '', building: '', capacity: 30 },
    )
  }, [open, editingRoom, form])

  const handleOpenChange = (next: boolean) => {
    if (!next) setFormError(null)
    onOpenChange(next)
  }

  const mutation = useMutation({
    mutationFn: (values: RoomValues) => {
      const payload = {
        code: values.code.trim().toUpperCase(),
        name: values.name.trim(),
        building: values.building?.trim() ?? '',
        capacity: values.capacity,
      }
      return isEditing
        ? updateRoom(editingRoom.id, payload)
        : createRoom(payload)
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['timetable'] })
      onSaved()
      handleOpenChange(false)
    },
    onError: (err) =>
      applyServerFormErrors(
        err,
        ['code', 'name', 'building', 'capacity'],
        form.setError,
        setFormError,
        t('timetable.errors.forbidden'),
        t('timetable.errors.unexpected'),
      ),
  })

  const translateErr = (msg?: string) =>
    msg?.startsWith('timetable.') ? t(msg) : msg

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogContent>
        <div className="space-y-4">
          <div>
            <DialogTitle>
              {isEditing
                ? t('timetable.rooms.editTitle')
                : t('timetable.rooms.createTitle')}
            </DialogTitle>
            <DialogDescription>
              {t('timetable.rooms.formSubtitle')}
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
                <Label htmlFor="room-code">{t('academics.fields.code')} *</Label>
                <Input id="room-code" placeholder="A-101" {...form.register('code')} />
                {form.formState.errors.code && (
                  <p className="text-xs text-destructive">
                    {translateErr(form.formState.errors.code.message)}
                  </p>
                )}
              </div>
              <div className="space-y-1">
                <Label htmlFor="room-capacity">
                  {t('timetable.fields.capacity')} *
                </Label>
                <Input
                  id="room-capacity"
                  type="number"
                  min={1}
                  {...form.register('capacity')}
                />
                {form.formState.errors.capacity && (
                  <p className="text-xs text-destructive">
                    {translateErr(form.formState.errors.capacity.message)}
                  </p>
                )}
              </div>
            </div>
            <div className="space-y-1">
              <Label htmlFor="room-name">{t('academics.fields.name')} *</Label>
              <Input id="room-name" placeholder="Lecture Hall 101" {...form.register('name')} />
              {form.formState.errors.name && (
                <p className="text-xs text-destructive">
                  {translateErr(form.formState.errors.name.message)}
                </p>
              )}
            </div>
            <div className="space-y-1">
              <Label htmlFor="room-building">{t('timetable.fields.building')}</Label>
              <Input id="room-building" placeholder="Main Building" {...form.register('building')} />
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

const scheduleSchema = z.object({
  name: z.string().trim().min(1, 'timetable.validation.nameRequired'),
})

type ScheduleValues = z.infer<typeof scheduleSchema>

export function BellScheduleFormDialog({
  open,
  onOpenChange,
  onSaved,
}: {
  open: boolean
  onOpenChange: (open: boolean) => void
  onSaved: () => void
}) {
  const { t } = useTranslation()
  const queryClient = useQueryClient()
  const [formError, setFormError] = useState<string | null>(null)

  const form = useForm<ScheduleValues>({
    resolver: zodResolver(scheduleSchema),
    defaultValues: { name: '' },
  })

  useEffect(() => {
    if (!open) return
    form.reset({ name: '' })
  }, [open, form])

  const handleOpenChange = (next: boolean) => {
    if (!next) setFormError(null)
    onOpenChange(next)
  }

  const mutation = useMutation({
    mutationFn: (values: ScheduleValues) =>
      createBellSchedule({ name: values.name.trim() }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['timetable'] })
      onSaved()
      handleOpenChange(false)
    },
    onError: (err) =>
      applyServerFormErrors(
        err,
        ['name'],
        form.setError,
        setFormError,
        t('timetable.errors.forbidden'),
        t('timetable.errors.unexpected'),
      ),
  })

  const translateErr = (msg?: string) =>
    msg?.startsWith('timetable.') ? t(msg) : msg

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogContent>
        <div className="space-y-4">
          <div>
            <DialogTitle>{t('timetable.schedules.createTitle')}</DialogTitle>
            <DialogDescription>
              {t('timetable.schedules.formSubtitle')}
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
              <Label htmlFor="schedule-name">{t('academics.fields.name')} *</Label>
              <Input
                id="schedule-name"
                placeholder="Standard 08:00 Schedule"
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
                  : t('timetable.schedules.createAction')}
              </Button>
            </div>
          </form>
        </div>
      </DialogContent>
    </Dialog>
  )
}
