/// Faqat mock rejim (`USE_MOCK_API=true`) uchun kontraktga mos dars jadvali.
/// Haqiqiy API rejimida bu fayl ishlatilmaydi.
///
/// - Dushanba–Juma: darslar bor (Chorshanbada bir nechta guruh uchun umumiy dars).
/// - Shanba: 1 ta dars.
/// - Yakshanba: bo'sh jadval.
Map<String, dynamic> mockTimetableFor(DateTime date) {
  const weekdayNames = [
    'Monday',
    'Tuesday',
    'Wednesday',
    'Thursday',
    'Friday',
    'Saturday',
    'Sunday',
  ];
  final iso = _iso(date);
  final lessons = (_lessonsByWeekday[date.weekday] ?? const [])
      .map(
        (l) => {
          ...l,
          'id': '${l['id']}-$iso',
          'date': iso,
          'weekday': date.weekday,
          'weekday_name': weekdayNames[date.weekday - 1],
        },
      )
      .toList();

  return {
    'date': iso,
    'weekday': date.weekday,
    'weekday_name': weekdayNames[date.weekday - 1],
    'count': lessons.length,
    'lessons': lessons,
  };
}

String _iso(DateTime d) =>
    '${d.year.toString().padLeft(4, '0')}-${d.month.toString().padLeft(2, '0')}-${d.day.toString().padLeft(2, '0')}';

Map<String, dynamic> _lesson({
  required String id,
  required int period,
  required String start,
  required String end,
  required String subjectCode,
  required String subjectName,
  required int credits,
  required String roomCode,
  required String roomName,
  required List<String> teachers,
  List<String> groups = const ['SE-26-01'],
}) => {
  'id': id,
  'period_number': period,
  'start_time': start,
  'end_time': end,
  'subject': {
    'id': 'mock-subject-$subjectCode',
    'code': subjectCode,
    'name': subjectName,
    'credits': credits,
  },
  'course_offering_code': '$subjectCode-FALL26-A',
  'room': {
    'id': 'mock-room-$roomCode',
    'code': roomCode,
    'name': roomName,
    'building': 'Main Building',
    'capacity': 60,
  },
  'teacher_names': teachers,
  'academic_group_codes': groups,
};

final Map<int, List<Map<String, dynamic>>> _lessonsByWeekday = {
  DateTime.monday: [
    _lesson(
      id: 'mock-mon-1',
      period: 1,
      start: '09:00:00',
      end: '10:20:00',
      subjectCode: 'CS101',
      subjectName: 'Introduction to Programming',
      credits: 6,
      roomCode: 'B-204',
      roomName: 'Lecture Hall 204',
      teachers: ['Alisher Valiyev'],
    ),
    _lesson(
      id: 'mock-mon-2',
      period: 2,
      start: '10:30:00',
      end: '11:50:00',
      subjectCode: 'MATH110',
      subjectName: 'Calculus I',
      credits: 5,
      roomCode: 'A-101',
      roomName: 'Room 101',
      teachers: ['Nodira Saidova'],
    ),
  ],
  DateTime.tuesday: [
    _lesson(
      id: 'mock-tue-1',
      period: 1,
      start: '09:00:00',
      end: '10:20:00',
      subjectCode: 'CS101',
      subjectName: 'Introduction to Programming',
      credits: 6,
      roomCode: 'LAB-3',
      roomName: 'Computer Lab 3',
      teachers: ['Alisher Valiyev', 'Bekzod Hamidov'],
    ),
  ],
  DateTime.wednesday: [
    _lesson(
      id: 'mock-wed-1',
      period: 2,
      start: '10:30:00',
      end: '11:50:00',
      subjectCode: 'ENG102',
      subjectName: 'Academic English',
      credits: 4,
      roomCode: 'C-310',
      roomName: 'Auditorium 310',
      teachers: ['Sarah Collins'],
      groups: ['SE-26-01', 'SE-26-02', 'CS-26-01'],
    ),
    _lesson(
      id: 'mock-wed-2',
      period: 3,
      start: '13:00:00',
      end: '14:20:00',
      subjectCode: 'PHYS101',
      subjectName: 'Physics I',
      credits: 5,
      roomCode: 'A-205',
      roomName: 'Physics Lab',
      teachers: [],
    ),
  ],
  DateTime.thursday: [
    _lesson(
      id: 'mock-thu-1',
      period: 1,
      start: '09:00:00',
      end: '10:20:00',
      subjectCode: 'MATH110',
      subjectName: 'Calculus I',
      credits: 5,
      roomCode: 'A-101',
      roomName: 'Room 101',
      teachers: ['Nodira Saidova'],
    ),
  ],
  DateTime.friday: [
    _lesson(
      id: 'mock-fri-1',
      period: 2,
      start: '10:30:00',
      end: '11:50:00',
      subjectCode: 'HIST100',
      subjectName: 'History of Uzbekistan',
      credits: 3,
      roomCode: 'B-112',
      roomName: 'Room 112',
      teachers: ['Jasur Ergashev'],
    ),
  ],
  DateTime.saturday: [
    _lesson(
      id: 'mock-sat-1',
      period: 1,
      start: '09:00:00',
      end: '10:20:00',
      subjectCode: 'PE100',
      subjectName: 'Physical Education',
      credits: 1,
      roomCode: 'GYM',
      roomName: 'Sports Hall',
      teachers: ['Rustam Karimov'],
    ),
  ],
};
