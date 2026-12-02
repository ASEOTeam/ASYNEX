import 'notifications_models.dart';

/// Ochilishi kerak bo'lgan bildirishnoma (masalan push bosilganda).
///
/// Backend FCM `data` payloadida `notification_id` va `announcement_id`
/// yuboradi (backend/apps/notifications/fcm.py). Inbox elementining `id` si
/// esa receipt ID — u payloadda yo'q, shuning uchun element shu ikki
/// identifikator bo'yicha qidiriladi.
class NotificationTarget {
  const NotificationTarget({
    this.notificationId = '',
    this.announcementId = '',
  });

  final String notificationId;
  final String announcementId;

  bool get isEmpty => notificationId.isEmpty && announcementId.isEmpty;

  bool matches(NotificationItem item) {
    if (notificationId.isNotEmpty) return item.notificationId == notificationId;
    return announcementId.isNotEmpty && item.announcementId == announcementId;
  }

  @override
  bool operator ==(Object other) =>
      other is NotificationTarget &&
      other.notificationId == notificationId &&
      other.announcementId == announcementId;

  @override
  int get hashCode => Object.hash(notificationId, announcementId);

  @override
  String toString() =>
      'NotificationTarget(notification: $notificationId, announcement: $announcementId)';
}
