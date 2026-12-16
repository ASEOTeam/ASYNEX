import { apiClient } from '@/api/client'
import type { PaginatedResponse } from '@/features/staffTeachers/api/staffTeachersApi'

export interface NotificationReceiptItem {
  id: string
  notification_id: string
  announcement_id: string
  announcement_status: string
  is_archived: boolean
  department_code: string
  department_name: string
  title: string
  message: string
  is_read: boolean
  read_at: string | null
  created_at: string
}

export interface UnreadCountResponse {
  unread_count: number
}

export async function listMyNotifications(params?: {
  page?: number
  page_size?: number
}): Promise<PaginatedResponse<NotificationReceiptItem>> {
  const response = await apiClient.get<
    PaginatedResponse<NotificationReceiptItem>
  >('/me/notifications/', { params })
  return response.data
}

export async function getUnreadNotificationCount(): Promise<UnreadCountResponse> {
  const response = await apiClient.get<UnreadCountResponse>(
    '/me/notifications/unread-count/',
  )
  return response.data
}

export async function markNotificationRead(
  receiptId: string,
): Promise<NotificationReceiptItem> {
  const response = await apiClient.patch<NotificationReceiptItem>(
    `/me/notifications/${receiptId}/read/`,
  )
  return response.data
}
