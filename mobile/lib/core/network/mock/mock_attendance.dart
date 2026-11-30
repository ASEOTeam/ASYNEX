import 'mock_timetable.dart';

/// Faqat mock rejim (`USE_MOCK_API=true`) uchun kontraktga mos davomat yozuvlari
/// (`GET /me/attendance/` ning `records` elementlari).
///
/// [today] dan oldingi [days] kun ichidagi mock dars jadvali asosida yasaladi:
/// ko'pchiligi `present`, orasida `late`, `excused` va `absent` ham bor.
/// Tartib backend bilan bir xil: yangi sana birinchi, kun ichida vaqt bo'yicha.
List<Map<String, dynamic>> mockAttendanceRecords(
  DateTime today, {
  int days = 35,
}) {
  final records = <Map<String, dynamic>>[];
  var index = 0;
  final start = DateTime(today.year, today.month, today.day);

  for (var offset = days - 1; offset >= 0; offset--) {
    final day = start.subtract(Duration(days: offset));
    final timetable = mockTimetableFor(day);
    for (final lesson in (timetable['lessons'] as List)) {
      final l = lesson as Map<String, dynamic>;
      final subject = l['subject'] as Map<String, dynamic>;
      final room = l['room'] as Map<String, dynamic>;
      final status = _statusFor(index++);
      records.add({
        'id': 'mock-att-${l['id']}',
        'session_id': 'mock-session-${l['id']}',
        'lesson_date': timetable['date'],
        'weekday': timetable['weekday'],
        'weekday_name': timetable['weekday_name'],
        'period_number': l['period_number'],
        'start_time': l['start_time'],
        'end_time': l['end_time'],
        'subject_code': subject['code'],
        'subject_name': subject['name'],
        'course_offering_code': l['course_offering_code'],
        'room_code': room['code'],
        'status': status.$1,
        'status_code': status.$2,
        'note': status.$3,
        'updated_at': '${timetable['date']}T${l['start_time']}+05:00',
      });
    }
  }

  records.sort((a, b) {
    final byDate = (b['lesson_date'] as String).compareTo(
      a['lesson_date'] as String,
    );
    if (byDate != 0) return byDate;
    return (a['start_time'] as String).compareTo(b['start_time'] as String);
  });
  return records;
}

(String, String, String) _statusFor(int i) {
  if (i % 11 == 4) return ('absent', 'A', '');
  if (i % 9 == 2) return ('late', 'L', '10 daqiqa kechikdi');
  if (i % 13 == 7) return ('excused', 'E', "Tibbiy ma'lumotnoma");
  return ('present', 'P', '');
}
