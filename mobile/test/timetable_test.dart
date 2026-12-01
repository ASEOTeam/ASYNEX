import 'dart:async';
import 'dart:convert';

import 'package:asynex_mobile/app.dart';
import 'package:asynex_mobile/core/di/services_scope.dart';
import 'package:asynex_mobile/core/network/api_client.dart';
import 'package:asynex_mobile/core/network/api_exception.dart';
import 'package:asynex_mobile/core/network/mock/mock_timetable.dart';
import 'package:asynex_mobile/features/auth/application/auth_controller.dart';
import 'package:asynex_mobile/features/auth/data/auth_models.dart';
import 'package:asynex_mobile/features/auth/data/token_storage.dart';
import 'package:asynex_mobile/features/timetable/application/timetable_controller.dart';
import 'package:asynex_mobile/features/timetable/data/timetable_models.dart';
import 'package:asynex_mobile/features/timetable/data/timetable_repository.dart';
import 'package:asynex_mobile/features/timetable/presentation/timetable_screen.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';

import 'helpers.dart';

/// docs/TEAM_API_HANDOFF.md 4.2 dagi namuna javob.
const _documentedResponse = {
  'date': '2026-11-17',
  'weekday': 2,
  'weekday_name': 'Tuesday',
  'count': 1,
  'lessons': [
    {
      'id': 'a1b2c3d4-0000-0000-0000-000000000001',
      'date': '2026-11-17',
      'weekday': 2,
      'weekday_name': 'Tuesday',
      'period_number': 1,
      'start_time': '09:00:00',
      'end_time': '10:20:00',
      'subject': {
        'id': 'sub-uuid',
        'code': 'CS101',
        'name': 'Introduction to Programming',
        'credits': 6,
      },
      'course_offering_code': 'CS101-FALL26-A',
      'room': {
        'id': 'room-uuid',
        'code': 'B-204',
        'name': 'Lecture Hall 204',
        'building': 'Main Building',
        'capacity': 60,
      },
      'teacher_names': ['Alisher Valiyev'],
      'academic_group_codes': ['SE-26-01'],
    },
  ],
};

/// Chorshanba, 2026-11-18 (mock: 2 ta dars, bittasi 3 guruh uchun umumiy).
DateTime wednesday() => DateTime(2026, 11, 18, 10, 30);

Map<String, dynamic> _emptyDay(DateTime d) => {
  ...mockTimetableFor(d),
  'count': 0,
  'lessons': <Object>[],
};

void main() {
  group('Timetable parsing', () {
    test('parses the documented response', () {
      final t = DailyTimetable.fromJson(_documentedResponse);
      expect(t.date, DateTime(2026, 11, 17));
      expect(t.weekday, 2);
      expect(t.lessons, hasLength(1));

      final lesson = t.lessons.single;
      expect(lesson.startLabel, '09:00');
      expect(lesson.endLabel, '10:20');
      expect(lesson.periodNumber, 1);
      expect(lesson.subject.name, 'Introduction to Programming');
      expect(lesson.subject.credits, 6);
      expect(lesson.room.label, 'B-204 · Lecture Hall 204 · Main Building');
      expect(lesson.teacherNames, ['Alisher Valiyev']);
      expect(lesson.academicGroupCodes, ['SE-26-01']);
    });

    test('tolerates empty lessons and blank room fields', () {
      final t = DailyTimetable.fromJson({
        'date': '2026-11-22',
        'weekday': 7,
        'weekday_name': 'Sunday',
        'count': 0,
        'lessons': <Object>[],
      });
      expect(t.isEmpty, isTrue);

      const room = LessonRoom(id: 'r', code: 'GYM', name: '', building: '');
      expect(room.label, 'GYM');
    });

    test('formats API dates as YYYY-MM-DD', () {
      expect(
        TimetableRepository.formatApiDate(DateTime(2026, 3, 5)),
        '2026-03-05',
      );
    });
  });

  group('TimetableRepository', () {
    test('sends authenticated request with date query', () async {
      final storage = InMemoryTokenStorage();
      await storage.save(const AuthTokens(access: 'acc', refresh: 'ref'));
      late http.Request captured;
      final api = ApiClient(
        baseUrl: 'http://x/api/v1',
        tokenStorage: storage,
        httpClient: MockClient((request) async {
          captured = request;
          return http.Response(jsonEncode(_documentedResponse), 200);
        }),
      );

      final t = await TimetableRepository(api).fetchDay(DateTime(2026, 11, 17));

      expect(captured.method, 'GET');
      expect(captured.url.path, '/api/v1/me/timetable/');
      expect(captured.url.queryParameters, {'date': '2026-11-17'});
      expect(captured.headers['Authorization'], 'Bearer acc');
      expect(t.lessons, hasLength(1));
    });

    test('expired access token is refreshed transparently', () async {
      final s = TestStack();
      await s.repository.login(loginId: validLoginId, password: validPassword);
      final before = await s.storage.read();
      s.backend.expireAccessTokens();

      final t = await s.timetable.fetchDay(wednesday());

      expect(t.lessons, hasLength(2));
      expect((await s.storage.read())!.access, isNot(before!.access));
    });

    test('server error becomes ApiException', () async {
      final s = TestStack(timetableBuilder: (_) => null);
      await s.repository.login(loginId: validLoginId, password: validPassword);
      await expectLater(
        s.timetable.fetchDay(wednesday()),
        throwsA(isA<ApiException>().having((e) => e.statusCode, 'status', 500)),
      );
    });

    test('non-student 403 surfaces backend detail', () async {
      final storage = InMemoryTokenStorage();
      await storage.save(const AuthTokens(access: 'a', refresh: 'r'));
      final api = ApiClient(
        baseUrl: 'http://x/api/v1',
        tokenStorage: storage,
        httpClient: MockClient(
          (_) async => http.Response(
            jsonEncode({
              'detail': 'You do not have permission to perform this action.',
            }),
            403,
          ),
        ),
      );
      await expectLater(
        TimetableRepository(api).fetchDay(wednesday()),
        throwsA(isA<ApiException>().having((e) => e.statusCode, 'status', 403)),
      );
    });
  });

  group('TimetableController', () {
    late TestStack s;

    setUp(() async {
      s = TestStack();
      await s.repository.login(loginId: validLoginId, password: validPassword);
    });

    test('starts on today and navigates days', () async {
      final c = TimetableController(s.timetable, clock: wednesday);
      expect(c.date, DateTime(2026, 11, 18));
      expect(c.isToday, isTrue);

      await c.load();
      expect(c.timetable!.lessons, hasLength(2));

      await c.nextDay();
      expect(c.date, DateTime(2026, 11, 19));
      expect(c.isToday, isFalse);
      expect(c.timetable!.weekday, DateTime.thursday);

      await c.previousDay();
      await c.previousDay();
      expect(c.date, DateTime(2026, 11, 17));

      await c.selectDate(DateTime(2026, 11, 22, 23, 59));
      expect(c.date, DateTime(2026, 11, 22));
      expect(c.timetable!.isEmpty, isTrue);

      await c.goToToday();
      expect(c.isToday, isTrue);
    });

    test('ignores a stale response after the date changed', () async {
      final gates = <String, Completer<http.Response>>{};
      final storage = InMemoryTokenStorage();
      await storage.save(const AuthTokens(access: 'a', refresh: 'r'));
      final api = ApiClient(
        baseUrl: 'http://x/api/v1',
        tokenStorage: storage,
        httpClient: MockClient((request) {
          final date = request.url.queryParameters['date']!;
          return (gates[date] = Completer<http.Response>()).future;
        }),
      );
      final c = TimetableController(TimetableRepository(api), clock: wednesday);

      final first = c.load(); // 2026-11-18
      await Future<void>.delayed(Duration.zero);
      final second = c.nextDay(); // 2026-11-19
      await Future<void>.delayed(Duration.zero);

      gates['2026-11-19']!.complete(
        http.Response(
          jsonEncode(mockTimetableFor(DateTime(2026, 11, 19))),
          200,
        ),
      );
      await second;
      gates['2026-11-18']!.complete(
        http.Response(
          jsonEncode(mockTimetableFor(DateTime(2026, 11, 18))),
          200,
        ),
      );
      await first;

      expect(c.timetable!.date, DateTime(2026, 11, 19));
      expect(c.isLoading, isFalse);
    });

    test('error clears data and exposes message', () async {
      final failing = TestStack(timetableBuilder: (_) => null);
      await failing.repository.login(
        loginId: validLoginId,
        password: validPassword,
      );
      final c = TimetableController(failing.timetable, clock: wednesday);
      await c.load();
      expect(c.timetable, isNull);
      expect(c.error, isNotNull);
    });
  });

  group('TimetableScreen', () {
    Future<TestStack> pumpScreen(
      WidgetTester tester, {
      Map<String, dynamic>? Function(DateTime)? builder,
      Duration latency = Duration.zero,
    }) async {
      final s = TestStack(latency: latency, timetableBuilder: builder);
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
          child: const MaterialApp(home: TimetableScreen(clock: wednesday)),
        ),
      );
      return s;
    }

    testWidgets('shows loading then multiple lessons with shared groups', (
      tester,
    ) async {
      await pumpScreen(tester, latency: const Duration(milliseconds: 100));

      expect(find.byKey(const Key('timetable-loading')), findsOneWidget);

      await tester.pumpAndSettle();
      expect(find.byKey(const Key('timetable-loading')), findsNothing);
      expect(find.byType(LessonCard), findsNWidgets(2));
      expect(find.text('Chorshanba · Bugun'), findsOneWidget);
      expect(find.text('18-noyabr, 2026'), findsOneWidget);

      expect(find.text('Academic English'), findsOneWidget);
      expect(find.text('10:30'), findsOneWidget);
      expect(find.text('11:50'), findsOneWidget);
      expect(find.text('Sarah Collins'), findsOneWidget);
      expect(
        find.text('C-310 · Auditorium 310 · Main Building'),
        findsOneWidget,
      );
      for (final group in ['SE-26-01', 'SE-26-02', 'CS-26-01']) {
        expect(find.widgetWithText(Chip, group), findsWidgets);
      }
    });

    testWidgets('previous / next day navigation reloads lessons', (
      tester,
    ) async {
      await pumpScreen(tester);
      await tester.pumpAndSettle();

      await tester.tap(find.byKey(const Key('next-day-button')));
      await tester.pumpAndSettle();
      expect(find.text('Payshanba'), findsOneWidget);
      expect(find.text('19-noyabr, 2026'), findsOneWidget);
      expect(find.byType(LessonCard), findsOneWidget);
      expect(find.byKey(const Key('today-button')), findsOneWidget);

      await tester.tap(find.byKey(const Key('previous-day-button')));
      await tester.tap(find.byKey(const Key('previous-day-button')));
      await tester.pumpAndSettle();
      expect(find.text('Seshanba'), findsOneWidget);
      expect(
        find.text('LAB-3 · Computer Lab 3 · Main Building'),
        findsOneWidget,
      );
      expect(find.text('Alisher Valiyev, Bekzod Hamidov'), findsOneWidget);

      await tester.tap(find.byKey(const Key('today-button')));
      await tester.pumpAndSettle();
      expect(find.text('Chorshanba · Bugun'), findsOneWidget);
    });

    testWidgets('date picker selects a day (Sunday → empty state)', (
      tester,
    ) async {
      await pumpScreen(tester);
      await tester.pumpAndSettle();

      await tester.tap(find.byKey(const Key('pick-date-button')));
      await tester.pumpAndSettle();
      await tester.tap(find.text('22'));
      await tester.tap(find.text('Tanlash'));
      await tester.pumpAndSettle();

      expect(find.text('Yakshanba'), findsOneWidget);
      expect(find.byKey(const Key('timetable-empty')), findsOneWidget);
      expect(find.text("Bu kunda dars yo'q"), findsOneWidget);
    });

    testWidgets('empty response shows empty state', (tester) async {
      await pumpScreen(tester, builder: _emptyDay);
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('timetable-empty')), findsOneWidget);
      expect(find.byType(LessonCard), findsNothing);
    });

    testWidgets('API error shows error state and retry recovers', (
      tester,
    ) async {
      var fail = true;
      await pumpScreen(
        tester,
        builder: (d) => fail ? null : mockTimetableFor(d),
      );
      await tester.pumpAndSettle();

      expect(find.byKey(const Key('timetable-error')), findsOneWidget);
      expect(find.text("Jadvalni yuklab bo'lmadi"), findsOneWidget);

      fail = false;
      await tester.tap(find.byKey(const Key('timetable-retry')));
      await tester.pumpAndSettle();
      expect(find.byType(LessonCard), findsNWidgets(2));
    });

    testWidgets('pull-to-refresh reloads the day', (tester) async {
      var calls = 0;
      await pumpScreen(
        tester,
        builder: (d) {
          calls++;
          return mockTimetableFor(d);
        },
      );
      await tester.pumpAndSettle();
      expect(calls, 1);

      await tester.fling(
        find.byKey(const Key('timetable-list')),
        const Offset(0, 400),
        1000,
      );
      await tester.pumpAndSettle();
      expect(calls, 2);
    });
  });

  group('Dashboard integration', () {
    testWidgets('opens timetable and returns to login when session ends', (
      tester,
    ) async {
      final s = TestStack();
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

      await tester.tap(find.byKey(const Key('open-timetable')));
      await tester.pumpAndSettle();
      expect(find.text('Dars jadvali'), findsOneWidget);
      expect(find.byKey(const Key('pick-date-button')), findsOneWidget);

      // Refresh token ham yaroqsiz → sessiya tugaydi, Login ekraniga qaytadi.
      await tester.runAsync(
        () => s.storage.save(const AuthTokens(access: 'bad', refresh: 'bad')),
      );
      await tester.tap(find.byKey(const Key('next-day-button')));
      await tester.pumpAndSettle();

      expect(s.controller.status, AuthStatus.unauthenticated);
      expect(find.byKey(const Key('login-button')), findsOneWidget);
      expect(find.byKey(const Key('pick-date-button')), findsNothing);
    });
  });
}
