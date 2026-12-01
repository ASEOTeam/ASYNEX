/// Faqat mock rejim (`USE_MOCK_API=true`) uchun kontraktga mos bildirishnomalar
/// (`GET /me/notifications/` ning `results` elementlari).
///
/// [count] ta element, yangilari birinchi: birinchi 4 tasi o'qilmagan,
/// ba'zilari arxivlangan e'lonlar (sarlavha niqoblangan, matn bo'sh).
List<Map<String, dynamic>> mockNotificationReceipts(
  DateTime now, {
  int count = 27,
}) {
  const departments = [
    ('CE', 'Kompyuter injiniringi'),
    ('SE', 'Dasturiy injiniring'),
    ('REG', 'Registrator ofisi'),
  ];
  const topics = [
    (
      'Imtihon jadvali e\'lon qilindi',
      'Kuzgi semestr yakuniy imtihonlari jadvali portalga joylandi. Iltimos, o\'z vaqtingizni tekshiring.',
    ),
    (
      'Kutubxona ish vaqti o\'zgardi',
      'Dekabr oyida kutubxona 08:00 dan 21:00 gacha ishlaydi.',
    ),
    (
      'Sport musobaqasi',
      'Shanba kuni fakultetlararo futbol musobaqasi bo\'lib o\'tadi. Ishtirok etish uchun ro\'yxatdan o\'ting.',
    ),
    (
      'Seminar: sun\'iy intellekt',
      'Payshanba kuni soat 15:00 da 204-xonada ochiq seminar bo\'ladi.',
    ),
    (
      'To\'lov muddati eslatmasi',
      'Kontrakt to\'lovining ikkinchi qismi muddati 15-dekabr.',
    ),
  ];

  final result = <Map<String, dynamic>>[];
  for (var i = 0; i < count; i++) {
    final created = now.subtract(Duration(hours: 5 + i * 19));
    final dept = departments[i % departments.length];
    final topic = topics[i % topics.length];
    final archived = i % 6 == 5;
    final read = i >= 4;
    result.add({
      'id': 'mock-receipt-${i + 1}',
      'notification_id': 'mock-notification-${i + 1}',
      'announcement_id': 'mock-announcement-${i + 1}',
      'announcement_status': archived ? 'archived' : 'published',
      'is_archived': archived,
      'department_code': dept.$1,
      'department_name': dept.$2,
      'title': archived ? 'Archived Announcement' : topic.$1,
      'message': archived ? '' : topic.$2,
      'is_read': read,
      'read_at': read
          ? created.add(const Duration(hours: 2)).toUtc().toIso8601String()
          : null,
      'created_at': created.toUtc().toIso8601String(),
    });
  }
  return result;
}
