import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useTranslation } from 'react-i18next'
import { AlertCircle, Bell, Check } from 'lucide-react'
import { ApiError } from '@/api/client'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import {
  getUnreadNotificationCount,
  listMyNotifications,
  markNotificationRead,
} from '@/features/notifications/api/notificationsApi'

export function NotificationsPage() {
  const { t } = useTranslation()
  const queryClient = useQueryClient()
  const [page, setPage] = useState(1)
  const [actionError, setActionError] = useState<string | null>(null)

  const unreadQuery = useQuery({
    queryKey: ['notifications', 'unread-count'],
    queryFn: getUnreadNotificationCount,
    retry: false,
  })

  const listQuery = useQuery({
    queryKey: ['notifications', 'list', page],
    queryFn: () => listMyNotifications({ page, page_size: 20 }),
    retry: false,
  })

  const markReadMutation = useMutation({
    mutationFn: markNotificationRead,
    onSuccess: () => {
      setActionError(null)
      void queryClient.invalidateQueries({ queryKey: ['notifications'] })
    },
    onError: (err) => {
      setActionError(
        err instanceof ApiError
          ? err.message
          : t('notifications.errors.unexpected'),
      )
    },
  })

  const notifications = listQuery.data?.results ?? []
  const unreadCount = unreadQuery.data?.unread_count ?? 0
  const hasNext = Boolean(listQuery.data?.next)
  const hasPrevious = Boolean(listQuery.data?.previous)

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2.5">
          <Bell className="h-6 w-6 text-primary" />
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-foreground">
              {t('notifications.title')}
            </h1>
            <p className="text-sm text-muted-foreground">
              {t('notifications.subtitle')}
            </p>
          </div>
        </div>
        {!unreadQuery.isError && (
          <Badge variant={unreadCount > 0 ? 'warning' : 'muted'}>
            {t('notifications.unreadBadge', { count: unreadCount })}
          </Badge>
        )}
      </div>

      {actionError && (
        <div
          role="alert"
          className="flex items-start gap-2 rounded-md border border-destructive/40 bg-destructive/10 p-3 text-sm text-destructive"
        >
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
          <span>{actionError}</span>
        </div>
      )}

      <Card>
        <CardHeader>
          <CardTitle>{t('notifications.inboxTitle')}</CardTitle>
          <CardDescription>{t('notifications.inboxSubtitle')}</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {listQuery.isLoading ? (
            <p className="py-8 text-center text-sm text-muted-foreground">
              {t('notifications.loading')}
            </p>
          ) : listQuery.isError ? (
            <div
              role="alert"
              className="flex items-start gap-2 rounded-md border border-amber-500/40 bg-amber-500/10 p-4 text-sm text-amber-800 dark:text-amber-300"
            >
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
              <span>
                {listQuery.error instanceof ApiError &&
                listQuery.error.status === 403
                  ? t('notifications.errors.studentOnlyInbox')
                  : listQuery.error instanceof ApiError
                    ? listQuery.error.message
                    : t('notifications.errors.unexpected')}
              </span>
            </div>
          ) : notifications.length === 0 ? (
            <p className="py-8 text-center text-sm text-muted-foreground">
              {t('notifications.empty')}
            </p>
          ) : (
            <div className="space-y-3">
              {notifications.map((item) => (
                <div
                  key={item.id}
                  className={
                    item.is_read
                      ? 'rounded-lg border border-border bg-card p-4'
                      : 'rounded-lg border border-primary/40 bg-primary/5 p-4'
                  }
                >
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <div className="space-y-1">
                      <div className="flex flex-wrap items-center gap-2">
                        <h4 className="font-semibold text-foreground">
                          {item.title}
                        </h4>
                        <Badge variant="muted">{item.department_code}</Badge>
                        {!item.is_read && (
                          <Badge variant="warning">
                            {t('notifications.unread')}
                          </Badge>
                        )}
                      </div>
                      <p className="text-sm text-muted-foreground">
                        {item.message}
                      </p>
                    </div>

                    {!item.is_read && (
                      <Button
                        type="button"
                        size="sm"
                        variant="outline"
                        disabled={markReadMutation.isPending}
                        onClick={() => markReadMutation.mutate(item.id)}
                      >
                        <Check className="h-3.5 w-3.5" />
                        {t('notifications.markRead')}
                      </Button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}

          {(hasPrevious || hasNext) && (
            <div className="flex items-center justify-between pt-2">
              <Button
                type="button"
                variant="outline"
                size="sm"
                disabled={!hasPrevious}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
              >
                {t('staffTeachers.pagination.previous')}
              </Button>
              <span className="text-xs text-muted-foreground">
                {t('staffTeachers.pagination.page', { page })}
              </span>
              <Button
                type="button"
                variant="outline"
                size="sm"
                disabled={!hasNext}
                onClick={() => setPage((p) => p + 1)}
              >
                {t('staffTeachers.pagination.next')}
              </Button>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
