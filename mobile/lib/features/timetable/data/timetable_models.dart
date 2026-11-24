/// `GET /me/timetable/?date=YYYY-MM-DD` javobi
/// (backend/apps/timetable/views.py + serializers.py).
class DailyTimetable {
  const DailyTimetable({
    required this.date,
    required this.weekday,
    required this.weekdayName,
    required this.lessons,
  });

  final DateTime date;

  /// ISO hafta kuni: 1 = Dushanba ... 7 = Yakshanba.
  final int weekday;
  final String weekdayName;
  final List<Lesson> lessons;

  bool get isEmpty => lessons.isEmpty;

  factory DailyTimetable.fromJson(Map<String, dynamic> json) => DailyTimetable(
    date: DateTime.parse(json['date'] as String),
    weekday: json['weekday'] as int,
    weekdayName: (json['weekday_name'] as String?) ?? '',
    lessons: ((json['lessons'] as List?) ?? const [])
        .map((e) => Lesson.fromJson(e as Map<String, dynamic>))
        .toList(),
  );
}

/// `StudentTimetableLessonSerializer`.
class Lesson {
  const Lesson({
    required this.id,
    required this.periodNumber,
    required this.startTime,
    required this.endTime,
    required this.subject,
    required this.courseOfferingCode,
    required this.room,
    required this.teacherNames,
    required this.academicGroupCodes,
  });

  final String id;
  final int periodNumber;

  /// Backend formati `HH:MM:SS`.
  final String startTime;
  final String endTime;
  final LessonSubject subject;
  final String courseOfferingCode;
  final LessonRoom room;
  final List<String> teacherNames;

  /// Bir nechta guruh uchun umumiy (shared) darsda bir nechta kod bo'ladi.
  final List<String> academicGroupCodes;

  /// `09:00:00` → `09:00`
  String get startLabel => _hhmm(startTime);
  String get endLabel => _hhmm(endTime);

  static String _hhmm(String value) =>
      value.length >= 5 ? value.substring(0, 5) : value;

  factory Lesson.fromJson(Map<String, dynamic> json) => Lesson(
    id: json['id'].toString(),
    periodNumber: (json['period_number'] as num?)?.toInt() ?? 0,
    startTime: json['start_time'] as String,
    endTime: json['end_time'] as String,
    subject: LessonSubject.fromJson(json['subject'] as Map<String, dynamic>),
    courseOfferingCode: (json['course_offering_code'] as String?) ?? '',
    room: LessonRoom.fromJson(json['room'] as Map<String, dynamic>),
    teacherNames: _strings(json['teacher_names']),
    academicGroupCodes: _strings(json['academic_group_codes']),
  );

  static List<String> _strings(Object? value) =>
      value is List ? value.map((e) => e.toString()).toList() : const [];
}

class LessonSubject {
  const LessonSubject({
    required this.id,
    required this.code,
    required this.name,
    required this.credits,
  });

  final String id;
  final String code;
  final String name;
  final int? credits;

  factory LessonSubject.fromJson(Map<String, dynamic> json) => LessonSubject(
    id: json['id'].toString(),
    code: (json['code'] as String?) ?? '',
    name: (json['name'] as String?) ?? '',
    credits: (json['credits'] as num?)?.toInt(),
  );
}

class LessonRoom {
  const LessonRoom({
    required this.id,
    required this.code,
    required this.name,
    required this.building,
    this.capacity,
  });

  final String id;
  final String code;
  final String name;
  final String building;
  final int? capacity;

  /// Masalan: `B-204 · Lecture Hall 204 · Main Building`
  String get label => [
    code,
    name,
    building,
  ].where((part) => part.trim().isNotEmpty).join(' · ');

  factory LessonRoom.fromJson(Map<String, dynamic> json) => LessonRoom(
    id: json['id'].toString(),
    code: (json['code'] as String?) ?? '',
    name: (json['name'] as String?) ?? '',
    building: (json['building'] as String?) ?? '',
    capacity: (json['capacity'] as num?)?.toInt(),
  );
}
