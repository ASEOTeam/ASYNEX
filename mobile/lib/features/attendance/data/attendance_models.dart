/// `GET /me/attendance/` javobi
/// (backend/apps/attendance/views.py `StudentAttendanceHistoryView` +
/// serializers.py `StudentOwnAttendanceHistorySerializer`).
class AttendanceHistory {
  const AttendanceHistory({
    required this.count,
    required this.summary,
    required this.records,
  });

  final int count;
  final AttendanceSummary summary;

  /// Backend tartibi: yangi sanalar birinchi, bir kun ichida dars vaqti bo'yicha.
  final List<AttendanceRecord> records;

  bool get isEmpty => records.isEmpty;

  factory AttendanceHistory.fromJson(Map<String, dynamic> json) {
    final records = ((json['records'] as List?) ?? const [])
        .map((e) => AttendanceRecord.fromJson(e as Map<String, dynamic>))
        .toList();
    return AttendanceHistory(
      count: (json['count'] as num?)?.toInt() ?? records.length,
      summary: AttendanceSummary.fromJson(
        (json['summary'] as Map<String, dynamic>?) ?? const {},
      ),
      records: records,
    );
  }
}

/// Backend hisoblagan statistika (`summary`): har bir holat bo'yicha soni.
class AttendanceSummary {
  const AttendanceSummary({
    required this.present,
    required this.absent,
    required this.late,
    required this.excused,
  });

  final int present;
  final int absent;
  final int late;
  final int excused;

  int countOf(AttendanceStatus status) => switch (status) {
    AttendanceStatus.present => present,
    AttendanceStatus.absent => absent,
    AttendanceStatus.late => late,
    AttendanceStatus.excused => excused,
    AttendanceStatus.unknown => 0,
  };

  factory AttendanceSummary.fromJson(Map<String, dynamic> json) {
    int read(String key) => (json[key] as num?)?.toInt() ?? 0;
    return AttendanceSummary(
      present: read('present'),
      absent: read('absent'),
      late: read('late'),
      excused: read('excused'),
    );
  }
}

/// Backenddagi `AttendanceRecord.AttendanceStatus` qiymatlari.
enum AttendanceStatus {
  present('present', 'Qatnashgan'),
  late('late', 'Kechikkan'),
  excused('excused', 'Sababli'),
  absent('absent', 'Qatnashmagan'),

  /// Kelajakda backend yangi holat qo'shsa, ilova yiqilmasligi uchun.
  unknown('', "Noma'lum");

  const AttendanceStatus(this.apiValue, this.label);

  final String apiValue;

  /// Foydalanuvchiga ko'rsatiladigan o'zbekcha nom.
  final String label;

  static AttendanceStatus parse(Object? value) {
    for (final s in values) {
      if (s != unknown && s.apiValue == value) return s;
    }
    return unknown;
  }
}

class AttendanceRecord {
  const AttendanceRecord({
    required this.id,
    required this.sessionId,
    required this.lessonDate,
    required this.weekday,
    required this.periodNumber,
    required this.startTime,
    required this.endTime,
    required this.subjectCode,
    required this.subjectName,
    required this.courseOfferingCode,
    required this.roomCode,
    required this.status,
    required this.note,
    this.updatedAt,
  });

  final String id;
  final String sessionId;
  final DateTime lessonDate;

  /// ISO hafta kuni: 1 = Dushanba ... 7 = Yakshanba.
  final int weekday;
  final int periodNumber;

  /// Backend formati `HH:MM:SS`.
  final String startTime;
  final String endTime;
  final String subjectCode;
  final String subjectName;
  final String courseOfferingCode;
  final String roomCode;
  final AttendanceStatus status;

  /// O'qituvchi izohi (bo'sh bo'lishi mumkin).
  final String note;
  final DateTime? updatedAt;

  /// `08:00:00` → `08:00`
  String get startLabel => _hhmm(startTime);
  String get endLabel => _hhmm(endTime);

  static String _hhmm(String value) =>
      value.length >= 5 ? value.substring(0, 5) : value;

  factory AttendanceRecord.fromJson(Map<String, dynamic> json) {
    final date = DateTime.parse(json['lesson_date'] as String);
    return AttendanceRecord(
      id: json['id'].toString(),
      sessionId: (json['session_id'] ?? '').toString(),
      lessonDate: DateTime(date.year, date.month, date.day),
      weekday: (json['weekday'] as num?)?.toInt() ?? date.weekday,
      periodNumber: (json['period_number'] as num?)?.toInt() ?? 0,
      startTime: (json['start_time'] as String?) ?? '',
      endTime: (json['end_time'] as String?) ?? '',
      subjectCode: (json['subject_code'] as String?) ?? '',
      subjectName: (json['subject_name'] as String?) ?? '',
      courseOfferingCode: (json['course_offering_code'] as String?) ?? '',
      roomCode: (json['room_code'] as String?) ?? '',
      status: AttendanceStatus.parse(json['status']),
      note: (json['note'] as String?) ?? '',
      updatedAt: DateTime.tryParse((json['updated_at'] as String?) ?? ''),
    );
  }
}
