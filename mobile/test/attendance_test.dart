import 'dart:async';
import 'dart:convert';

import 'package:asynex_mobile/app.dart';
import 'package:asynex_mobile/core/di/services_scope.dart';
import 'package:asynex_mobile/core/network/api_client.dart';
import 'package:asynex_mobile/core/network/api_exception.dart';
import 'package:asynex_mobile/core/network/mock/mock_attendance.dart';
import 'package:asynex_mobile/features/attendance/application/attendance_controller.dart';
import 'package:asynex_mobile/features/attendance/data/attendance_models.dart';
import 'package:asynex_mobile/features/attendance/data/attendance_repository.dart';
import 'package:asynex_mobile/features/attendance/presentation/attendance_screen.dart';
import 'package:asynex_mobile/features/auth/data/auth_models.dart';
import 'package:asynex_mobile/features/auth/data/token_storage.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';

import 'helpers.dart';

/// docs/API_CONTRACTS.md 2.12 dagi namuna javob.
const _documentedResponse = {
  'count': 2,
  'summary': {'present': 1, 'absent': 0, 'late': 1, 'excused': 0},
  'records': [
    {
      'id': 'bb0e8400-e29b-41d4-a716-446655440002',
      'session_id': 'aa0e8400-e29b-41d4-a716-446655440002',
      'lesson_date': '2026-10-12',
      'weekday': 1,
      'weekday_name': 'Monday',
      'period_number': 1,
      'start_time': '08:00:00',
      'end_time': '09:20:00',
      'subject_code': 'CS101',
      'subject_name': 'Introduction to Programming',
      'course_offering_code': 'CS101-A',
      'room_code': 'A-101',
      'status': 'late',
      'status_code': 'L',
      'note': '5 min late',
      'updated_at': '2026-10-12T08:10:00+05:00',
    },
    {
      'id': 'bb0e8400-e29b-41d4-a716-446655440001',
      'session_id': 'aa0e8400-e29b-41d4-a716-446655440001',
      'lesson_date': '2026-10-05',
      'weekday': 1,
      'weekday_name': 'Monday',
      'period_number': 1,
      'start_time': '08:00:00',
      'end_time': '09:20:00',
      'subject_code': 'CS101',
      'subject_name': 'Introduction to Programming',
      'course_offering_code': 'CS101-A',
      'room_code': 'A-101',
      'status': 'present',
      'status_code': 'P',
      'note': '',
      'updated_at': '2026-10-05T08:05:00+05:00',
    },
  ],
};

List<Map<String, dynamic>> _documentedRecords() =>
    (_documentedResponse['records'] as List).cast<Map<String, dynamic>>();

/// Chorshanba, 2026-11-18 — testlardagi "bugun".
DateTime wednesday() => DateTime(2026, 11, 18, 10, 30);

/// 2 hafta mock yozuvlar (bugungi kunga nisbatan).
List<Map<String, dynamic>> _twoWeeks() =>
    mockAttendanceRecords(wednesday(), days: 14);

Future<ApiClient> _capturingApi(
  void Function(http.Request) onRequest, {
  int status = 200,
  Object body = _documentedResponse,
}) async {
  final storage = InMemoryTokenStorage();
  await storage.save(const AuthTokens(access: 'acc', refresh: 'ref'));
  return ApiClient(
    baseUrl: 'http://x/api/v1',
    tokenStorage: storage,
    httpClient: MockClient((request) async {
      onRequest(request);
      return http.Response(jsonEncode(body), status);
    }),
  );
}

void main() {
  group('Attendance parsing', () {
    test('parses the documented response', () {
      final h = AttendanceHistory.fromJson(_documentedResponse);
      expect(h.count, 2);
      expect(h.summary.present, 1);
      expect(h.summary.late, 1);
      expect(h.summary.absent, 0);
      expect(h.summary.excused, 0);
      expect(h.records, hasLength(2));

      final r = h.records.first;
      expect(r.id, 'bb0e8400-e29b-41d4-a716-446655440002');
      expect(r.sessionId, 'aa0e8400-e29b-41d4-a716-446655440002');
      expect(r.lessonDate, DateTime(2026, 10, 12));
      expect(r.weekday, 1);
      expect(r.periodNumber, 1);
      expect(r.startLabel, '08:00');
      expect(r.endLabel, '09:20');
      expect(r.subjectCode, 'CS101');
      expect(r.subjectName, 'Introduction to Programming');
      expect(r.courseOfferingCode, 'CS101-A');
      expect(r.roomCode, 'A-101');
      expect(r.status, AttendanceStatus.late);
      expect(r.note, '5 min late');
      expect(r.updatedAt, isNotNull);
      expect(h.records.last.status, AttendanceStatus.present);
    });

    test('maps every backend status and tolerates unknown values', () {
      expect(AttendanceStatus.parse('present'), AttendanceStatus.present);
      expect(AttendanceStatus.parse('absent'), AttendanceStatus.absent);
      expect(AttendanceStatus.parse('late'), AttendanceStatus.late);
      expect(AttendanceStatus.parse('excused'), AttendanceStatus.excused);
      expect(AttendanceStatus.parse('weird'), AttendanceStatus.unknown);
      expect(AttendanceStatus.parse(null), AttendanceStatus.unknown);
    });

    test('empty response and missing summary give zeros', () {
      final h = AttendanceHistory.fromJson({'count': 0, 'records': <Object>[]});
      expect(h.isEmpty, isTrue);
      for (final s in AttendanceStatus.values) {
        expect(h.summary.countOf(s), 0);
      }
    });
  });

  group('AttendanceRepository', () {
    test('requests full history without query params', () async {
      late http.Request captured;
      final api = await _capturingApi((r) => captured = r);

      final h = await AttendanceRepository(api).fetchHistory();

      expect(captured.method, 'GET');
      expect(captured.url.path, '/api/v1/me/attendance/');
      expect(captured.url.queryParameters, isEmpty);
      expect(captured.headers['Authorization'], 'Bearer acc');
      expect(h.records, hasLength(2));
    });

    test('sends date_from / date_to for a period', () async {
      late http.Request captured;
      final api = await _capturingApi((r) => captured = r);

      await AttendanceRepository(
        api,
      ).fetchHistory(from: DateTime(2026, 11, 1), to: DateTime(2026, 11, 18));

      expect(captured.url.queryParameters, {
        'date_from': '2026-11-01',
        'date_to': '2026-11-18',
      });
    });

    test('expired access token is refreshed transparently', () async {
      final s = TestStack(attendanceBuilder: _documentedRecords);
      await s.repository.login(loginId: validLoginId, password: validPassword);
      final before = await s.storage.read();
      s.backend.expireAccessTokens();

      final h = await s.attendance.fetchHistory();

      expect(h.records, hasLength(2));
      expect((await s.storage.read())!.access, isNot(before!.access));
    });

    test('server error becomes ApiException', () async {
      final s = TestStack(attendanceBuilder: () => null);
      await s.repository.login(loginId: validLoginId, password: validPassword);
      await expectLater(
        s.attendance.fetchHistory(),
        throwsA(isA<ApiException>().having((e) => e.statusCode, 'status', 500)),
      );
    });

    test('non-student 403 surfaces backend detail', () async {
      final api = await _capturingApi(
        (_) {},
        status: 403,
        body: {'detail': 'You do not have permission to perform this action.'},
      );
      await expectLater(
        AttendanceRepository(api).fetchHistory(),
        throwsA(
          isA<ApiException>()
              .having((e) => e.statusCode, 'status', 403)
              .having(
                (e) => e.message,
                'message',
                'You do not have permission to perform this action.',
              ),
        ),
      );
    });
  });

  group('MockBackend /me/attendance/', () {
    late TestStack s;

    setUp(() async {
      s = TestStack(attendanceBuilder: _twoWeeks);
      await s.repository.login(loginId: validLoginId, password: validPassword);
    });

    test('filters by range and computes a consistent summary', () async {
      final all = await s.attendance.fetchHistory();
      final week = await s.attendance.fetchHistory(
        from: DateTime(2026, 11, 16),
        to: DateTime(2026, 11, 18),
      );

      expect(week.records.length, lessThan(all.records.length));
      expect(week.count, week.records.length);
      for (final r in week.records) {
        expect(r.lessonDate.isBefore(DateTime(2026, 11, 16)), isFalse);
        expect(r.lessonDate.isAfter(DateTime(2026, 11, 18)), isFalse);
      }
      final summed = AttendanceStatus.values
          .map(all.summary.countOf)
          .reduce((a, b) => a + b);
      expect(summed, all.count);
      // Yangi sana birinchi.
      expect(all.records.first.lessonDate, DateTime(2026, 11, 18));
    });

    test('rejects date_to earlier than date_from and student_id', () async {
      await expectLater(
        s.api.get('/me/attendance/?date_from=2026-11-18&date_to=2026-11-01'),
        throwsA(isA<ApiException>().having((e) => e.statusCode, 'status', 400)),
      );
      await expectLater(
        s.api.get('/me/attendance/?student_id=1'),
        throwsA(isA<ApiException>().having((e) => e.statusCode, 'status', 403)),
      );
    });
  });

  group('AttendanceController', () {
    late TestStack s;

    setUp(() async {
      s = TestStack(attendanceBuilder: _twoWeeks);
      await s.repository.login(loginId: validLoginId, password: validPassword);
    });

    test('defaults to the full history', () async {
      final c = AttendanceController(s.attendance, clock: wednesday);
      expect(c.period, AttendancePeriod.all);
      expect(c.from, isNull);
      expect(c.to, isNull);
      await c.load();
      expect(c.history!.isEmpty, isFalse);
      expect(c.isLoading, isFalse);
    });

    test('period filters translate to inclusive date ranges', () async {
      final c = AttendanceController(s.attendance, clock: wednesday);

      await c.selectPeriod(AttendancePeriod.last7Days);
      expect(c.from, DateTime(2026, 11, 12));
      expect(c.to, DateTime(2026, 11, 18));
      for (final r in c.history!.records) {
        expect(r.lessonDate.isBefore(DateTime(2026, 11, 12)), isFalse);
      }

      await c.selectPeriod(AttendancePeriod.last30Days);
      expect(c.from, DateTime(2026, 10, 20));

      // Teskari tanlangan oraliq to'g'rilanadi.
      await c.selectRange(DateTime(2026, 11, 17), DateTime(2026, 11, 16, 9));
      expect(c.period, AttendancePeriod.custom);
      expect(c.from, DateTime(2026, 11, 16));
      expect(c.to, DateTime(2026, 11, 17));
      expect(c.history!.records.map((r) => r.lessonDate).toSet(), {
        DateTime(2026, 11, 16),
        DateTime(2026, 11, 17),
      });
    });

    test('ignores a stale response after the filter changed', () async {
      final gates = <String, Completer<http.Response>>{};
      final storage = InMemoryTokenStorage();
      await storage.save(const AuthTokens(access: 'a', refresh: 'r'));
      final api = ApiClient(
        baseUrl: 'http://x/api/v1',
        tokenStorage: storage,
        httpClient: MockClient((request) {
          final key = request.url.queryParameters['date_from'] ?? 'all';
          return (gates[key] = Completer<http.Response>()).future;
        }),
      );
      final c = AttendanceController(
        AttendanceRepository(api),
        clock: wednesday,
      );

      final first = c.load(); // all
      await Future<void>.delayed(Duration.zero);
      final second = c.selectPeriod(AttendancePeriod.last7Days);
      await Future<void>.delayed(Duration.zero);

      gates['2026-11-12']!.complete(
        http.Response(
          jsonEncode({
            'count': 0,
            'summary': {'present': 0, 'absent': 0, 'late': 0, 'excused': 0},
            'records': <Object>[],
          }),
          200,
        ),
      );
      await second;
      gates['all']!.complete(
        http.Response(jsonEncode(_documentedResponse), 200),
      );
      await first;

      expect(c.history!.isEmpty, isTrue);
      expect(c.isLoading, isFalse);
    });

    test('error clears data and exposes message', () async {
      final failing = TestStack(attendanceBuilder: () => null);
      await failing.repository.login(
        loginId: validLoginId,
        password: validPassword,
      );
      final c = AttendanceController(failing.attendance, clock: wednesday);
      await c.load();
      expect(c.history, isNull);
      expect(c.error, isNotNull);
    });
  });

  group('AttendanceScreen', () {
    Future<TestStack> pumpScreen(
      WidgetTester tester, {
      List<Map<String, dynamic>>? Function()? builder,
      Duration latency = Duration.zero,
    }) async {
      final s = TestStack(
        latency: latency,
        attendanceBuilder: builder ?? _documentedRecords,
      );
      await tester.runAsync(
        () =>
            s.repository.login(loginId: validLoginId, password: validPassword),
      );
      await tester.pumpWidget(
        ServicesScope(
          timetable: s.timetable,
          attendance: s.attendance,
          grades: s.grades,
          notifications: s.notifications,
          unreadCount: s.unreadCount,
          child: const MaterialApp(home: AttendanceScreen(clock: wednesday)),
        ),
      );
      return s;
    }

    testWidgets('shows loading, then summary and records with statuses', (
      tester,
    ) async {
      await pumpScreen(tester, latency: const Duration(milliseconds: 100));

      expect(find.byKey(const Key('attendance-loading')), findsOneWidget);

      await tester.pumpAndSettle();
      expect(find.byKey(const Key('attendance-loading')), findsNothing);
      expect(find.byKey(const Key('attendance-summary')), findsOneWidget);
      expect(find.text('Jami: 2 ta dars'), findsOneWidget);
      expect(find.byType(AttendanceRecordCard), findsNWidgets(2));

      // Holat belgilari: matn + rang + ikonka.
      final late = find.byKey(
        const Key('status-bb0e8400-e29b-41d4-a716-446655440002'),
      );
      expect(
        find.descendant(of: late, matching: find.text('Kechikkan')),
        findsOneWidget,
      );
      expect(
        find.descendant(of: late, matching: find.byIcon(Icons.schedule)),
        findsOneWidget,
      );
      final present = find.byKey(
        const Key('status-bb0e8400-e29b-41d4-a716-446655440001'),
      );
      expect(
        find.descendant(of: present, matching: find.text('Qatnashgan')),
        findsOneWidget,
      );

      expect(find.text('5 min late'), findsOneWidget);
      expect(find.text('Dushanba, 12-oktabr, 2026'), findsOneWidget);
      expect(find.text('Dushanba, 5-oktabr, 2026'), findsOneWidget);
      expect(find.text('A-101'), findsNWidgets(2));
      expect(find.text('Butun davr'), findsOneWidget);
    });

    testWidgets('empty response shows empty state', (tester) async {
      await pumpScreen(tester, builder: () => []);
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('attendance-empty')), findsOneWidget);
      expect(find.text("Davomat yozuvlari yo'q"), findsOneWidget);
      expect(find.byType(AttendanceRecordCard), findsNothing);
    });

    testWidgets('API error shows error state and retry recovers', (
      tester,
    ) async {
      var fail = true;
      await pumpScreen(
        tester,
        builder: () => fail ? null : _documentedRecords(),
      );
      await tester.pumpAndSettle();

      expect(find.byKey(const Key('attendance-error')), findsOneWidget);
      expect(find.text("Davomatni yuklab bo'lmadi"), findsOneWidget);

      fail = false;
      await tester.tap(find.byKey(const Key('attendance-retry')));
      await tester.pumpAndSettle();
      expect(find.byType(AttendanceRecordCard), findsNWidgets(2));
    });

    testWidgets('pull-to-refresh reloads the history', (tester) async {
      var calls = 0;
      await pumpScreen(
        tester,
        builder: () {
          calls++;
          return _documentedRecords();
        },
      );
      await tester.pumpAndSettle();
      expect(calls, 1);

      await tester.fling(
        find.byKey(const Key('attendance-list')),
        const Offset(0, 400),
        1000,
      );
      await tester.pumpAndSettle();
      expect(calls, 2);
    });

    testWidgets('period chip filters records via the API', (tester) async {
      await pumpScreen(tester, builder: _twoWeeks);
      await tester.pumpAndSettle();
      final allCount = tester
          .widgetList(find.byType(AttendanceRecordCard, skipOffstage: false))
          .length;
      expect(allCount, greaterThan(0));

      await tester.tap(find.byKey(const Key('period-last7Days')));
      await tester.pumpAndSettle();

      expect(find.text('12-noyabr, 2026 – 18-noyabr, 2026'), findsOneWidget);
      final chip = tester.widget<ChoiceChip>(
        find.byKey(const Key('period-last7Days')),
      );
      expect(chip.selected, isTrue);
      // Eng eski ko'rinadigan sana 12-noyabrdan oldin emas.
      expect(
        find.textContaining('11-noyabr', skipOffstage: false),
        findsNothing,
      );
    });

    testWidgets('custom chip opens the date range picker', (tester) async {
      await pumpScreen(tester);
      await tester.pumpAndSettle();

      await tester.tap(find.byKey(const Key('period-custom')));
      await tester.pumpAndSettle();
      expect(find.text('Davrni tanlang'), findsOneWidget);

      // Bekor qilinsa filtr o'zgarmaydi.
      await tester.tap(find.byType(CloseButton));
      await tester.pumpAndSettle();
      expect(find.text('Butun davr'), findsOneWidget);
    });
  });

  group('Dashboard integration', () {
    testWidgets('opens attendance from the dashboard', (tester) async {
      final s = TestStack(attendanceBuilder: _documentedRecords);
      await tester.runAsync(
        () => s.controller.login(validLoginId, validPassword),
      );
      await tester.pumpWidget(
        AsynexApp(
          controller: s.controller,
          timetableRepository: s.timetable,
          attendanceRepository: s.attendance,
          gradesRepository: s.grades,
          notificationsRepository: s.notifications,
        ),
      );
      await tester.pumpAndSettle();

      await tester.tap(find.byKey(const Key('open-attendance')));
      await tester.pumpAndSettle();
      expect(find.text('Davomat'), findsOneWidget);
      expect(find.byKey(const Key('attendance-summary')), findsOneWidget);
      expect(find.byType(AttendanceRecordCard), findsNWidgets(2));
    });
  });
}
