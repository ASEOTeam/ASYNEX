import '../../../core/network/api_client.dart';
import 'notifications_models.dart';

/// Talabaning bildirishnomalar qutisi (backend/apps/notifications/me_urls.py).
///
/// Talaba shaxsi JWT tokendan olinadi — qo'shimcha identifikator yuborilmaydi.
class NotificationsRepository {
  NotificationsRepository(this.api);

  final ApiClient api;

  static const defaultPageSize = 20;

  /// `GET /me/notifications/?page=&page_size=` — yangilari birinchi.
  Future<NotificationsPage> fetchPage({
    int page = 1,
    int pageSize = defaultPageSize,
  }) async {
    return NotificationsPage.fromJson(
      await api.get('/me/notifications/?page=$page&page_size=$pageSize'),
    );
  }

  /// `GET /me/notifications/unread-count/` → `{"unread_count": N}`.
  Future<int> fetchUnreadCount() async {
    final json = await api.get('/me/notifications/unread-count/');
    return (json['unread_count'] as num?)?.toInt() ?? 0;
  }

  /// `PATCH /me/notifications/{id}/read/` — yangilangan elementni qaytaradi.
  /// Backend idempotent: allaqachon o'qilgan bo'lsa ham `200`.
  Future<NotificationItem> markAsRead(String receiptId) async {
    return NotificationItem.fromJson(
      await api.patch('/me/notifications/$receiptId/read/'),
    );
  }
}
