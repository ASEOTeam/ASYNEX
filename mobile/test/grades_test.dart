import 'dart:async';
import 'dart:convert';

import 'package:asynex_mobile/app.dart';
import 'package:asynex_mobile/core/di/services_scope.dart';
import 'package:asynex_mobile/core/network/api_client.dart';
import 'package:asynex_mobile/core/network/api_exception.dart';
import 'package:asynex_mobile/core/network/mock/mock_grades.dart';
import 'package:asynex_mobile/features/auth/data/auth_models.dart';
import 'package:asynex_mobile/features/auth/data/token_storage.dart';
import 'package:asynex_mobile/features/grades/application/grades_controller.dart';
import 'package:asynex_mobile/features/grades/data/grades_models.dart';
import 'package:asynex_mobile/features/grades/data/grades_repository.dart';
import 'package:asynex_mobile/features/grades/presentation/grades_screen.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';

import 'helpers.dart';

/// docs/API_CONTRACTS.md 2.17 dagi namuna javob.
const _documentedResponse = {
  'count': 1,
  'total_credits_awarded': 4,
  'gpa': null,
  'courses': [
    {
      'enrollment_id': '32ec9db2-82cc-4f77-a46c-288983d825e8',
      'enrollment_status': 'completed',
      'is_active': false,
      'enrollment_date': '2026-09-02',
      'course_offering_id': '11104ccb-c99e-408c-9868-0b63963676bd',
      'course_offering_code': 'CS302-A',
      'subject_code': 'CS302',
      'subject_name': 'Advanced Databases',
      'subject_credits': 4,
      'academic_term_id': '5e3bace6-78b4-4697-9321-ac7266060251',
      'academic_term_name': '2026-2027 Fall Semester',
      'assessments': [
        {
          'id': 'cc0e8400-e29b-41d4-a716-446655440001',
          'assessment_id': '8f849a3f-6af6-40d8-b150-ca5317504b5e',
          'assessment_title': 'Midterm Exam',
          'assessment_type': 'midterm',
          'score': '27.50',
          'max_score': '30.00',
          'feedback': 'Well structured queries',
          'graded_by': 'f956f029-26e6-4cb8-b44e-3c063bf98b79',
          'updated_at': '2026-11-16T18:31:00+05:00',
        },
      ],
      'final_grade': {
        'id': 'dd0e8400-e29b-41d4-a716-446655440001',
        'numeric_score': '92.00',
        'letter_grade': 'A',
        'credits_awarded': 4,
        'note': 'Excellent performance',
        'awarded_by': 'f956f029-26e6-4cb8-b44e-3c063bf98b79',
        'updated_at': '2026-11-16T18:32:00+05:00',
      },
    },
  ],
};

List<Map<String, dynamic>> _documentedCourses() =>
    (_documentedResponse['courses'] as List).cast<Map<String, dynamic>>();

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
  group('Grades parsing', () {
    test('parses the documented response', () {
      final g = GradesOverview.fromJson(_documentedResponse);
      expect(g.count, 1);
      expect(g.totalCreditsAwarded, 4);
      expect(g.gpa, isNull);

      final c = g.courses.single;
      expect(c.enrollmentId, '32ec9db2-82cc-4f77-a46c-288983d825e8');
      expect(c.enrollmentStatus, EnrollmentStatus.completed);
      expect(c.isActive, isFalse);
      expect(c.enrollmentDate, DateTime(2026, 9, 2));
      expect(c.courseOfferingCode, 'CS302-A');
      expect(c.subjectCode, 'CS302');
      expect(c.subjectName, 'Advanced Databases');
      expect(c.subjectCredits, 4);
      expect(c.academicTermId, '5e3bace6-78b4-4697-9321-ac7266060251');
      expect(c.academicTermName, '2026-2027 Fall Semester');

      final a = c.assessments.single;
      expect(a.title, 'Midterm Exam');
      expect(a.type, 'midterm');
      expect(a.typeLabel, 'Oraliq nazorat');
      expect(a.score, 27.5);
      expect(a.maxScore, 30);
      expect(a.ratio, closeTo(0.9167, 0.001));
      expect(a.feedback, 'Well structured queries');
      expect(a.updatedAt, isNotNull);

      final f = c.finalGrade!;
      expect(f.numericScore, 92);
      expect(f.letterGrade, 'A');
      expect(f.creditsAwarded, 4);
      expect(f.note, 'Excellent performance');
    });

    test('handles null GPA, missing final grade and optional nulls', () {
      final g = GradesOverview.fromJson({
        'count': 1,
        'total_credits_awarded': 0,
        'gpa': null,
        'courses': [
          {
            'enrollment_id': 'e1',
            'enrollment_status': 'active',
            'is_active': true,
            'enrollment_date': '2026-09-01',
            'course_offering_id': 'co1',
            'course_offering_code': 'X-A',
            'subject_code': 'X',
            'subject_name': 'Subject X',
            'subject_credits': null,
            'academic_term_id': 't1',
            'academic_term_name': 'Term 1',
            'assessments': [],
            'final_grade': null,
          },
        ],
      });
      final c = g.courses.single;
      expect(g.gpa, isNull);
      expect(c.finalGrade, isNull);
      expect(c.subjectCredits, isNull);
      expect(c.assessments, isEmpty);

      final partial = FinalGrade.fromJson({
        'id': 'f',
        'numeric_score': null,
        'letter_grade': '',
        'credits_awarded': null,
        'note': '',
        'updated_at': null,
      });
      expect(partial.numericScore, isNull);
      expect(partial.creditsAwarded, isNull);
    });

    test('accepts numeric GPA when the backend provides it', () {
      expect(GradesOverview.fromJson({'gpa': '3.75'}).gpa, 3.75);
      expect(GradesOverview.fromJson({'gpa': 3.5}).gpa, 3.5);
    });

    test('derives distinct terms from courses and formats scores', () {
      final g = GradesOverview.fromJson({'courses': mockGradeCourses()});
      expect(g.terms.map((t) => t.id), [mockFallTermId, mockSpringTermId]);
      expect(formatScore(27.5), '27.5');
      expect(formatScore(30), '30');
      expect(formatScore(9.25), '9.25');
    });
  });

  group('GradesRepository', () {
    test('requests all grades without filter', () async {
      late http.Request captured;
      final api = await _capturingApi((r) => captured = r);

      final g = await GradesRepository(api).fetchGrades();

      expect(captured.method, 'GET');
      expect(captured.url.path, '/api/v1/me/grades/');
      expect(captured.url.queryParameters, isEmpty);
      expect(captured.headers['Authorization'], 'Bearer acc');
      expect(g.courses, hasLength(1));
    });

    test('sends academic_term filter', () async {
      late http.Request captured;
      final api = await _capturingApi((r) => captured = r);

      await GradesRepository(api).fetchGrades(academicTermId: 'term-uuid');

      expect(captured.url.queryParameters, {'academic_term': 'term-uuid'});
    });

    test('expired access token is refreshed transparently', () async {
      final s = TestStack();
      await s.repository.login(loginId: validLoginId, password: validPassword);
      final before = await s.storage.read();
      s.backend.expireAccessTokens();

      final g = await s.grades.fetchGrades();

      expect(g.courses, isNotEmpty);
      expect((await s.storage.read())!.access, isNot(before!.access));
    });

    test('server error and 403 become ApiException', () async {
      final s = TestStack(gradesBuilder: () => null);
      await s.repository.login(loginId: validLoginId, password: validPassword);
      await expectLater(
        s.grades.fetchGrades(),
        throwsA(isA<ApiException>().having((e) => e.statusCode, 'status', 500)),
      );

      final api = await _capturingApi(
        (_) {},
        status: 403,
        body: {'detail': 'You do not have permission to perform this action.'},
      );
      await expectLater(
        GradesRepository(api).fetchGrades(),
        throwsA(isA<ApiException>().having((e) => e.statusCode, 'status', 403)),
      );
    });
  });

  group('MockBackend /me/grades/', () {
    late TestStack s;

    setUp(() async {
      s = TestStack();
      await s.repository.login(loginId: validLoginId, password: validPassword);
    });

    test('filters by term and recomputes credits', () async {
      final all = await s.grades.fetchGrades();
      final spring = await s.grades.fetchGrades(
        academicTermId: mockSpringTermId,
      );
      final fall = await s.grades.fetchGrades(academicTermId: mockFallTermId);

      expect(all.count, 6);
      expect(all.totalCreditsAwarded, 7);
      expect(all.gpa, isNull);
      expect(spring.count, 3);
      expect(spring.totalCreditsAwarded, 7);
      expect(fall.count, 3);
      expect(fall.totalCreditsAwarded, 0);
      expect(
        fall.courses.every((c) => c.academicTermId == mockFallTermId),
        isTrue,
      );
    });

    test('rejects unknown term and student_id', () async {
      await expectLater(
        s.grades.fetchGrades(academicTermId: 'unknown'),
        throwsA(isA<ApiException>().having((e) => e.statusCode, 'status', 400)),
      );
      await expectLater(
        s.api.get('/me/grades/?student_id=1'),
        throwsA(isA<ApiException>().having((e) => e.statusCode, 'status', 403)),
      );
    });
  });

  group('GradesController', () {
    late TestStack s;

    setUp(() async {
      s = TestStack();
      await s.repository.login(loginId: validLoginId, password: validPassword);
    });

    test('loads all and keeps term choices while filtering', () async {
      final c = GradesController(s.grades);
      await c.load();
      expect(c.selectedTermId, isNull);
      expect(c.overview!.count, 6);
      expect(c.terms.map((t) => t.name), [
        '2026-2027 Fall Semester',
        '2025-2026 Spring Semester',
      ]);

      await c.selectTerm(mockSpringTermId);
      expect(c.selectedTermId, mockSpringTermId);
      expect(c.overview!.count, 3);
      expect(c.terms, hasLength(2)); // ro'yxat saqlanadi.

      await c.selectTerm(null);
      expect(c.overview!.count, 6);
    });

    test('ignores a stale response after the term changed', () async {
      final gates = <String, Completer<http.Response>>{};
      final storage = InMemoryTokenStorage();
      await storage.save(const AuthTokens(access: 'a', refresh: 'r'));
      final api = ApiClient(
        baseUrl: 'http://x/api/v1',
        tokenStorage: storage,
        httpClient: MockClient((request) {
          final key = request.url.queryParameters['academic_term'] ?? 'all';
          return (gates[key] = Completer<http.Response>()).future;
        }),
      );
      final c = GradesController(GradesRepository(api));

      final first = c.load();
      await Future<void>.delayed(Duration.zero);
      final second = c.selectTerm('t2');
      await Future<void>.delayed(Duration.zero);

      gates['t2']!.complete(
        http.Response(
          jsonEncode({
            'count': 0,
            'total_credits_awarded': 0,
            'gpa': null,
            'courses': <Object>[],
          }),
          200,
        ),
      );
      await second;
      gates['all']!.complete(
        http.Response(jsonEncode(_documentedResponse), 200),
      );
      await first;

      expect(c.overview!.isEmpty, isTrue);
      expect(c.isLoading, isFalse);
    });

    test('error clears data and exposes message', () async {
      final failing = TestStack(gradesBuilder: () => null);
      await failing.repository.login(
        loginId: validLoginId,
        password: validPassword,
      );
      final c = GradesController(failing.grades);
      await c.load();
      expect(c.overview, isNull);
      expect(c.error, isNotNull);
    });
  });

  group('GradesScreen', () {
    Future<TestStack> pumpScreen(
      WidgetTester tester, {
      List<Map<String, dynamic>>? Function()? builder,
      Duration latency = Duration.zero,
    }) async {
      final s = TestStack(latency: latency, gradesBuilder: builder);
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
          child: const MaterialApp(home: GradesScreen()),
        ),
      );
      return s;
    }

    testWidgets('shows loading, then overview, course and final grade', (
      tester,
    ) async {
      await pumpScreen(
        tester,
        builder: _documentedCourses,
        latency: const Duration(milliseconds: 100),
      );
      expect(find.byKey(const Key('grades-loading')), findsOneWidget);

      await tester.pumpAndSettle();
      expect(find.byKey(const Key('grades-loading')), findsNothing);
      expect(find.byKey(const Key('grades-overview')), findsOneWidget);
      expect(
        find.descendant(
          of: find.byKey(const Key('metric-credits')),
          matching: find.text('4'),
        ),
        findsOneWidget,
      );
      // GPA null — ko'rsatilmaydi.
      expect(find.byKey(const Key('metric-gpa')), findsNothing);
      expect(find.text('GPA'), findsNothing);

      expect(find.text('Advanced Databases'), findsOneWidget);
      expect(find.text('CS302 · CS302-A'), findsOneWidget);
      expect(find.text('2026-2027 Fall Semester'), findsWidgets);
      expect(find.text('4 kredit'), findsOneWidget);
      expect(find.text('Yakunlangan'), findsOneWidget);

      // Yakuniy natija.
      final fin = find.byKey(
        const Key('final-32ec9db2-82cc-4f77-a46c-288983d825e8'),
      );
      expect(
        find.descendant(of: fin, matching: find.text('A')),
        findsOneWidget,
      );
      expect(
        find.descendant(of: fin, matching: find.text('Ball: 92 · Kredit: 4')),
        findsOneWidget,
      );
      expect(find.text('Excellent performance'), findsOneWidget);

      // Oraliq baho.
      expect(find.text('Midterm Exam'), findsOneWidget);
      expect(find.text('Oraliq nazorat'), findsOneWidget);
      expect(find.text('27.5 / 30'), findsOneWidget);
      expect(find.text('Well structured queries'), findsOneWidget);
      expect(find.text('Yangilangan: 16-noyabr, 2026'), findsOneWidget);
    });

    testWidgets('multiple courses, assessments and missing final grades', (
      tester,
    ) async {
      await pumpScreen(tester);
      await tester.pumpAndSettle();

      // CS101: 3 ta oraliq baho bitta kurs ostida.
      final cs101 = find.byKey(
        const Key('course-ee000000-0000-4000-8000-000000000001'),
      );
      expect(
        find.descendant(of: cs101, matching: find.byType(AssessmentTile)),
        findsNWidgets(3),
      );
      expect(
        find.descendant(
          of: cs101,
          matching: find.text("Yakuniy baho hali qo'yilmagan"),
        ),
        findsOneWidget,
      );
      // ENG102: hali baho yo'q.
      await tester.scrollUntilVisible(
        find.byKey(
          const Key('no-assessments-ee000000-0000-4000-8000-000000000002'),
        ),
        300,
        scrollable: find.byType(Scrollable).last,
      );
      expect(find.text('Baholar hali kiritilmagan'), findsWidgets);
    });

    testWidgets('selecting a semester reloads results for that term', (
      tester,
    ) async {
      await pumpScreen(tester);
      await tester.pumpAndSettle();
      expect(find.text('Barcha semestrlar'), findsOneWidget);
      expect(find.text('Introduction to Programming'), findsOneWidget);

      await tester.ensureVisible(
        find.byKey(const Key('term-$mockSpringTermId')),
      );
      await tester.pumpAndSettle();
      await tester.tap(find.byKey(const Key('term-$mockSpringTermId')));
      await tester.pumpAndSettle();

      expect(find.text('Introduction to Programming'), findsNothing);
      expect(find.text('Computer Literacy'), findsOneWidget);
      final chip = tester.widget<ChoiceChip>(
        find.byKey(const Key('term-$mockSpringTermId')),
      );
      expect(chip.selected, isTrue);
      expect(
        find.descendant(
          of: find.byKey(const Key('metric-courses')),
          matching: find.text('3'),
        ),
        findsOneWidget,
      );

      await tester.ensureVisible(find.byKey(const Key('term-all')));
      await tester.pumpAndSettle();
      await tester.tap(find.byKey(const Key('term-all')));
      await tester.pumpAndSettle();
      expect(find.text('Introduction to Programming'), findsOneWidget);
    });

    testWidgets('empty response shows empty state', (tester) async {
      await pumpScreen(tester, builder: () => []);
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('grades-empty')), findsOneWidget);
      expect(find.text("Baholar hali yo'q"), findsOneWidget);
    });

    testWidgets('API error shows error state and retry recovers', (
      tester,
    ) async {
      var fail = true;
      await pumpScreen(
        tester,
        builder: () => fail ? null : _documentedCourses(),
      );
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('grades-error')), findsOneWidget);
      expect(find.text("Baholarni yuklab bo'lmadi"), findsOneWidget);

      fail = false;
      await tester.tap(find.byKey(const Key('grades-retry')));
      await tester.pumpAndSettle();
      expect(find.text('Advanced Databases'), findsOneWidget);
    });

    testWidgets('pull-to-refresh reloads grades', (tester) async {
      var calls = 0;
      await pumpScreen(
        tester,
        builder: () {
          calls++;
          return _documentedCourses();
        },
      );
      await tester.pumpAndSettle();
      expect(calls, 1);

      await tester.fling(
        find.byKey(const Key('grades-list')),
        const Offset(0, 400),
        1000,
      );
      await tester.pumpAndSettle();
      expect(calls, 2);
    });
  });

  group('Dashboard integration', () {
    testWidgets('opens grades from the dashboard', (tester) async {
      final s = TestStack(gradesBuilder: _documentedCourses);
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

      await tester.tap(find.byKey(const Key('open-grades')));
      await tester.pumpAndSettle();
      expect(find.text('Baholar'), findsOneWidget);
      expect(find.byKey(const Key('grades-overview')), findsOneWidget);
    });
  });
}
