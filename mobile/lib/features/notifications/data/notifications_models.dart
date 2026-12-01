/// `GET /me/notifications/` va `PATCH /me/notifications/{id}/read/` dagi
/// bitta element (backend/apps/notifications/serializers.py
/// `StudentNotificationReceiptSerializer`).
///
/// `id` — bu talabaning *receipt* (qabul qilish yozuvi) identifikatori;
/// o'qilgan deb belgilashda aynan shu ishlatiladi.
class NotificationItem {
  const NotificationItem({
    required this.id,
    required this.notificationId,
    required this.announcementId,
    required this.announcementStatus,
    required this.isArchived,
    required this.departmentCode,
    required this.departmentName,
    required this.title,
    required this.message,
    required this.isRead,
    this.readAt,
    this.createdAt,
  });

  final String id;
  final String notificationId;
  final String announcementId;
  final String announcementStatus;

  /// E'lon arxivlangan bo'lsa backend sarlavhani niqoblaydi
  /// (`"Archived Announcement"`) va `message` ni bo'sh qaytaradi.
  final bool isArchived;
  final String departmentCode;
  final String departmentName;
  final String title;
  final String message;
  final bool isRead;
  final DateTime? readAt;
  final DateTime? createdAt;

  bool get hasMessage => message.trim().isNotEmpty;

  /// `Kompyuter injiniringi (CE)` yoki faqat mavjud qismi; bo'lmasa bo'sh.
  String get departmentLabel {
    final name = departmentName.trim();
    final code = departmentCode.trim();
    if (name.isNotEmpty && code.isNotEmpty && name != code) {
      return '$name ($code)';
    }
    return name.isNotEmpty ? name : code;
  }

  NotificationItem copyWith({bool? isRead, DateTime? readAt}) =>
      NotificationItem(
        id: id,
        notificationId: notificationId,
        announcementId: announcementId,
        announcementStatus: announcementStatus,
        isArchived: isArchived,
        departmentCode: departmentCode,
        departmentName: departmentName,
        title: title,
        message: message,
        isRead: isRead ?? this.isRead,
        readAt: readAt ?? this.readAt,
        createdAt: createdAt,
      );

  factory NotificationItem.fromJson(Map<String, dynamic> json) {
    String str(String key) => (json[key] ?? '').toString();
    final readAt = DateTime.tryParse(str('read_at'));
    return NotificationItem(
      id: str('id'),
      notificationId: str('notification_id'),
      announcementId: str('announcement_id'),
      announcementStatus: str('announcement_status'),
      isArchived:
          json['is_archived'] == true ||
          json['announcement_status'] == 'archived',
      departmentCode: str('department_code'),
      departmentName: str('department_name'),
      title: str('title'),
      message: str('message'),
      isRead: (json['is_read'] as bool?) ?? readAt != null,
      readAt: readAt,
      createdAt: DateTime.tryParse(str('created_at')),
    );
  }
}

/// DRF `PageNumberPagination` javobi: `{count, next, previous, results}`.
class NotificationsPage {
  const NotificationsPage({
    required this.count,
    required this.hasNext,
    required this.items,
  });

  /// Barcha sahifalardagi umumiy son.
  final int count;

  /// `next` havolasi bor-yo'qligi — keyingi sahifa mavjudmi.
  final bool hasNext;
  final List<NotificationItem> items;

  factory NotificationsPage.fromJson(Map<String, dynamic> json) {
    final items = ((json['results'] as List?) ?? const [])
        .map((e) => NotificationItem.fromJson(e as Map<String, dynamic>))
        .toList();
    final next = json['next'];
    return NotificationsPage(
      count: (json['count'] as num?)?.toInt() ?? items.length,
      hasNext: next is String && next.isNotEmpty,
      items: items,
    );
  }
}
