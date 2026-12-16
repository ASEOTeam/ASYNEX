import { useTranslation } from 'react-i18next'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogTitle,
} from '@/components/ui/dialog'
import type { ManagedAnnouncementItem } from '@/features/announcements/api/announcementsApi'

export function AnnouncementDetailDialog({
  announcement,
  onClose,
}: {
  announcement: ManagedAnnouncementItem | null
  onClose: () => void
}) {
  const { t } = useTranslation()

  return (
    <Dialog
      open={announcement !== null}
      onOpenChange={(open) => {
        if (!open) onClose()
      }}
    >
      <DialogContent>
        {announcement && (
          <div className="space-y-4">
            <div className="space-y-1">
              <div className="flex flex-wrap items-center gap-2">
                <DialogTitle>{announcement.title}</DialogTitle>
                <Badge
                  variant={
                    announcement.status === 'published'
                      ? 'success'
                      : announcement.status === 'draft'
                        ? 'warning'
                        : 'muted'
                  }
                >
                  {t(`announcements.status.${announcement.status}`)}
                </Badge>
              </div>
              <DialogDescription>
                {announcement.department_code} — {announcement.department_name}{' '}
                · {announcement.author_name}
              </DialogDescription>
            </div>

            <div className="whitespace-pre-wrap rounded-md border border-border bg-muted/30 p-3 text-sm text-foreground">
              {announcement.content}
            </div>

            <div className="space-y-1 text-xs text-muted-foreground">
              <div>
                <strong>{t('announcements.fields.audience')}:</strong>{' '}
                {announcement.target_all_students
                  ? t('announcements.fields.targetAll')
                  : announcement.academic_groups.map((g) => g.code).join(', ') ||
                    t('announcements.fields.targetedStudents', {
                      count: announcement.students.length,
                    })}
              </div>
              {announcement.published_at && (
                <div>
                  <strong>{t('announcements.fields.publishedAt')}:</strong>{' '}
                  {new Date(announcement.published_at).toLocaleString()}
                </div>
              )}
            </div>

            <div className="flex justify-end">
              <Button type="button" variant="outline" onClick={onClose}>
                {t('students.codeDialog.done')}
              </Button>
            </div>
          </div>
        )}
      </DialogContent>
    </Dialog>
  )
}
