import 'dart:convert';

import 'package:asynex_mobile/app.dart';
import 'package:asynex_mobile/core/di/services_scope.dart';
import 'package:asynex_mobile/core/network/api_client.dart';
import 'package:asynex_mobile/core/network/mock/mock_notifications.dart';
import 'package:asynex_mobile/features/auth/data/auth_models.dart';
import 'package:asynex_mobile/features/auth/data/token_storage.dart';
import 'package:asynex_mobile/features/notifications/application/notifications_controller.dart';
import 'package:asynex_mobile/features/notifications/data/notifications_models.dart';
import 'package:asynex_mobile/features/notifications/data/notifications_repository.dart';
import 'package:asynex_mobile/features/notifications/presentation/notifications_screen.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';

import 'helpers.dart';

/// Backend `StudentNotificationReceiptSerializer` javobi namunasi.
const _publishedJson = {
  'id': '7c9e6679-7425-40de-944b-e07fc1f90ae7',
  'notification_id': '1b9d6bcd-bbfd-4b2d-9b5d-ab8dfbbd4bed',
  'announcement_id': '6ec0bd7f-11c0-43da-975e-2a8ad9ebae0b',
  'announcement_status': 'published',
  'is_archived': false,
  'department_code': 'CE',
  'department_name': 'Computer Engineering',
  'title': 'Exam schedule published',
  'message': 'Final exams start on 15 December.',
  'is_read': false,
  'read_at': null,
  'created_at': '2026-12-01T09:05:00+05:00',
};

const _archivedJson = {
  'id': 'a1',
  'notification_id': 'n1',
  'announcement_id': 'an1',
  'announcement_status': 'archived',
  'is_archived': true,
  'department_code': 'CE',
  'department_name': 'Computer Engineering',
  'title': 'Archived Announcement',
  'message': '',
  'is_read': true,
  'read_at': '2026-11-30T10:00:00Z',
  'created_at': '2026-11-29T10:00:00Z',
};

Map<String, dynamic> _receipt(
  int i, {
  bool read = false,
  bool archived = false,
  String? message,
}) => {
  'id': 'r$i',
  'notification_id': 'n$i',
  'announcement_id': 'a$i',
  'announcement_status': archived ? 'archived' : 'published',
  'is_archived': archived,
  'department_code': 'CE',
  'department_name': 'Computer Engineering',
  'title': archived ? 'Archived Announcement' : 'Notice $i',
  'message': archived ? '' : (message ?? 'Message $i'),
  'is_read': read,
  'read_at': read ? '2026-11-30T10:00:00Z' : null,
  'created_at': DateTime.utc(
    2026,
    11,
    30,
    12,
  ).subtract(Duration(hours: i)).toIso8601String(),
};

List<Map<String, dynamic>> _receipts(int count, {int unread = 2}) => [
  for (var i = 1; i <= count; i++) _receipt(i, read: i > unread),
];

Future<TestStack> _loggedInStack({
  List<Map<String, dynamic>>? Function()? builder,
}) async {
  final s = TestStack(notificationsBuilder: builder);
  await s.repository.login(loginId: validLoginId, password: validPassword);
  return s;
}

void main() {
  group('Notification parsing', () {
    test('parses a published notification', () {
      final n = NotificationItem.fromJson(_publishedJson);
      expect(n.id, '7c9e6679-7425-40de-944b-e07fc1f90ae7');
      expect(n.notificationId, '1b9d6bcd-bbfd-4b2d-9b5d-ab8dfbbd4bed');
      expect(n.announcementStatus, 'published');
      expect(n.isArchived, isFalse);
      expect(n.title, 'Exam schedule published');
      expect(n.message, 'Final exams start on 15 December.');
      expect(n.hasMessage, isTrue);
      expect(n.departmentLabel, 'Computer Engineering (CE)');
      expect(n.isRead, isFalse);
      expect(n.readAt, isNull);
      expect(n.createdAt, DateTime.utc(2026, 12, 1, 4, 5));
    });

    test('archived notification keeps provided title and empty message', () {
      final n = NotificationItem.fromJson(_archivedJson);
      expect(n.isArchived, isTrue);
      expect(n.title, 'Archived Announcement');
      expect(n.message, isEmpty);
      expect(n.hasMessage, isFalse);
      expect(n.isRead, isTrue);
      expect(n.readAt, isNotNull);
    });

    test('tolerates missing department and null fields', () {
      final n = NotificationItem.fromJson({
        'id': 'x',
        'title': 'T',
        'message': null,
        'is_read': null,
        'read_at': '2026-11-30T10:00:00Z',
        'created_at': null,
      });
      expect(n.departmentLabel, isEmpty);
      expect(n.hasMessage, isFalse);
      expect(n.isRead, isTrue, reason: 'read_at mavjud — o\'qilgan');
      expect(n.createdAt, isNull);
    });

    test('page parses pagination envelope', () {
      final page = NotificationsPage.fromJson({
        'count': 25,
        'next': 'http://x/api/v1/me/notifications/?page=2&page_size=20',
        'previous': null,
        'results': [_publishedJson, _archivedJson],
      });
      expect(page.count, 25);
      expect(page.hasNext, isTrue);
      expect(page.items, hasLength(2));
      expect(
        NotificationsPage.fromJson({'count': 0, 'next': null, 'results': []})
            .hasNext,
        isFalse,
      );
    });
  });

  group('NotificationsRepository', () {
    test('uses documented endpoints, methods and JWT header', () async {
      final requests = <http.Request>[];
      final storage = InMemoryTokenStorage();
      await storage.save(const AuthTokens(access: 'acc', refresh: 'ref'));
      final api = ApiClient(
        baseUrl: 'http://x/api/v1',
        tokenStorage: storage,
        httpClient: MockClient((r) async {
          requests.add(r);
          final body = r.url.path.endsWith('unread-count/')
              ? {'unread_count': 3}
              : r.method == 'PATCH'
              ? {
                  ..._publishedJson,
                  'is_read': true,
                  'read_at': '2026-12-01T10:00:00Z',
                }
              : {
                  'count': 1,
                  'next': null,
                  'previous': null,
                  'results': [_publishedJson],
                };
          return http.Response(jsonEncode(body), 200);
        }),
      );
      final repo = NotificationsRepository(api);

      final page = await repo.fetchPage(page: 2, pageSize: 20);
      expect(page.items.single.title, 'Exam schedule published');
      expect(await repo.fetchUnreadCount(), 3);
      final updated = await repo.markAsRead('r-1');
      expect(updated.isRead, isTrue);

      expect(requests[0].method, 'GET');
      expect(
        requests[0].url.toString(),
        'http://x/api/v1/me/notifications/?page=2&page_size=20',
      );
      expect(requests[1].url.path, '/api/v1/me/notifications/unread-count/');
      expect(requests[2].method, 'PATCH');
      expect(requests[2].url.path, '/api/v1/me/notifications/r-1/read/');
      for (final r in requests) {
        expect(r.headers['Authorization'], 'Bearer acc');
      }
    });
  });

  group('NotificationsController', () {
    test('loads first page and unread count', () async {
      final s = await _loggedInStack(builder: () => _receipts(5, unread: 2));
      final c = NotificationsController(s.notifications, s.unreadCount);
      await c.refresh();
      expect(c.items, hasLength(5));
      expect(c.hasLoaded, isTrue);
      expect(c.hasMore, isFalse);
      expect(c.error, isNull);
      expect(s.unreadCount.count, 2);
      expect(c.items.where((e) => !e.isRead), hasLength(2));
    });

    test('empty inbox', () async {
      final s = await _loggedInStack(builder: () => []);
      final c = NotificationsController(s.notifications, s.unreadCount);
      await c.refresh();
      expect(c.items, isEmpty);
      expect(c.hasLoaded, isTrue);
      expect(s.unreadCount.count, 0);
    });

    test('API error, then retry succeeds', () async {
      var fail = true;
      final s = await _loggedInStack(builder: () => fail ? null : _receipts(3));
      final c = NotificationsController(s.notifications, s.unreadCount);
      await c.refresh();
      expect(c.error, isNotNull);
      expect(c.items, isEmpty);

      fail = false;
      await c.refresh();
      expect(c.error, isNull);
      expect(c.items, hasLength(3));
    });

    test('paginates until the last page', () async {
      final s = await _loggedInStack(builder: () => _receipts(45));
      final c = NotificationsController(s.notifications, s.unreadCount);
      await c.refresh();
      expect(c.items, hasLength(20));
      expect(c.hasMore, isTrue);

      await c.loadMore();
      expect(c.items, hasLength(40));
      expect(c.hasMore, isTrue);

      await c.loadMore();
      expect(c.items, hasLength(45));
      expect(c.hasMore, isFalse);

      await c.loadMore(); // oxirgi sahifadan keyin so'rov yuborilmaydi.
      expect(s.backend.notificationPagesRequested, [1, 2, 3]);
      expect(c.items.map((e) => e.id).toSet(), hasLength(45));
    });

    test('load-more error keeps items and can be retried', () async {
      final s = await _loggedInStack(builder: () => _receipts(25));
      final c = NotificationsController(s.notifications, s.unreadCount);
      await c.refresh();

      s.backend.failNotificationsPage = 2;
      await c.loadMore();
      expect(c.loadMoreError, isNotNull);
      expect(c.items, hasLength(20));
      expect(c.hasMore, isTrue);

      s.backend.failNotificationsPage = null;
      await c.loadMore();
      expect(c.loadMoreError, isNull);
      expect(c.items, hasLength(25));
      expect(c.hasMore, isFalse);
    });

    test('mark as read updates item and decrements badge', () async {
      final s = await _loggedInStack(builder: () => _receipts(4, unread: 3));
      final c = NotificationsController(s.notifications, s.unreadCount);
      await c.refresh();
      expect(s.unreadCount.count, 3);

      expect(await c.markAsRead('r1'), isTrue);
      expect(c.itemById('r1')!.isRead, isTrue);
      expect(c.itemById('r1')!.readAt, isNotNull);
      expect(s.unreadCount.count, 2);
      await Future<void>.delayed(Duration.zero);
      await s.unreadCount.refresh();
      expect(s.unreadCount.count, 2, reason: 'server bilan mos');

      // Allaqachon o'qilgan — so'rov ham, kamayish ham yo'q.
      expect(await c.markAsRead('r4'), isTrue);
      expect(s.unreadCount.count, 2);
    });

    test('mark as read failure keeps unread state and badge', () async {
      final s = await _loggedInStack(builder: () => _receipts(2, unread: 2));
      final c = NotificationsController(s.notifications, s.unreadCount);
      await c.refresh();
      s.backend.failMarkRead = true;
      expect(await c.markAsRead('r1'), isFalse);
      expect(c.itemById('r1')!.isRead, isFalse);
      expect(s.unreadCount.count, 2);
    });

    test(
      'unread count keeps last value on error and resets on logout',
      () async {
        final s = await _loggedInStack(builder: () => _receipts(3, unread: 3));
        await s.unreadCount.refresh();
        expect(s.unreadCount.count, 3);
        s.backend.failUnreadCount = true;
        await s.unreadCount.refresh();
        expect(s.unreadCount.count, 3);
        s.unreadCount.reset();
        expect(s.unreadCount.count, isNull);
      },
    );
  });

  group('NotificationsScreen', () {
    Future<TestStack> pumpScreen(
      WidgetTester tester, {
      List<Map<String, dynamic>>? Function()? builder,
    }) async {
      final s = TestStack(notificationsBuilder: builder);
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
          child: const MaterialApp(home: NotificationsScreen()),
        ),
      );
      return s;
    }

    testWidgets('shows loading, then list with read/unread states', (
      tester,
    ) async {
      await pumpScreen(tester, builder: () => _receipts(3, unread: 1));
      expect(find.byKey(const Key('notifications-loading')), findsOneWidget);
      await tester.pumpAndSettle();

      expect(find.byKey(const Key('notifications-list')), findsOneWidget);
      expect(find.text('Notice 1'), findsOneWidget);
      expect(find.text('Message 1'), findsOneWidget);
      expect(find.text('Computer Engineering (CE)'), findsNWidgets(3));
      expect(find.byKey(const Key('unread-dot-r1')), findsOneWidget);
      expect(find.byKey(const Key('unread-dot-r2')), findsNothing);
      expect(find.text("1 ta o'qilmagan"), findsOneWidget);
    });

    testWidgets('empty state', (tester) async {
      await pumpScreen(tester, builder: () => []);
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('notifications-empty')), findsOneWidget);
      expect(find.byKey(const Key('notifications-unread-count')), findsNothing);
    });

    testWidgets('error state and retry', (tester) async {
      var fail = true;
      await pumpScreen(tester, builder: () => fail ? null : _receipts(2));
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('notifications-error')), findsOneWidget);

      fail = false;
      await tester.tap(find.byKey(const Key('notifications-retry')));
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('notifications-error')), findsNothing);
      expect(find.text('Notice 2'), findsOneWidget);
    });

    testWidgets('scrolling to the end loads the next page', (tester) async {
      final s = await pumpScreen(tester, builder: () => _receipts(27));
      await tester.pumpAndSettle();
      expect(find.text('Notice 27'), findsNothing);

      await tester.scrollUntilVisible(
        find.byKey(const Key('notifications-end')),
        400,
        scrollable: find.byType(Scrollable).first,
      );
      await tester.pumpAndSettle();
      expect(s.backend.notificationPagesRequested, [1, 2]);
      expect(find.text('Notice 27'), findsOneWidget);
    });

    testWidgets('pull-to-refresh reloads the list', (tester) async {
      final s = await pumpScreen(tester, builder: () => _receipts(2));
      await tester.pumpAndSettle();
      await tester.fling(find.text('Notice 1'), const Offset(0, 400), 1000);
      await tester.pumpAndSettle();
      expect(s.backend.notificationPagesRequested, [1, 1]);
    });

    testWidgets('archived announcement shows title and no content', (
      tester,
    ) async {
      await pumpScreen(
        tester,
        builder: () => [_receipt(1, archived: true, read: false)],
      );
      await tester.pumpAndSettle();
      expect(find.text('Archived Announcement'), findsOneWidget);
      expect(find.byKey(const Key('archived-r1')), findsOneWidget);
      expect(
        find.text("Bu e'lon arxivlangan, uning matni endi mavjud emas."),
        findsOneWidget,
      );

      await tester.tap(find.text('Archived Announcement'));
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('detail-archived')), findsOneWidget);
      expect(find.byKey(const Key('detail-title')), findsOneWidget);
    });

    testWidgets('empty message on a published notification', (tester) async {
      await pumpScreen(tester, builder: () => [_receipt(1, message: '')]);
      await tester.pumpAndSettle();
      expect(find.text("Xabar matni yo'q."), findsOneWidget);
    });

    testWidgets('opening a notification marks it read and updates badge', (
      tester,
    ) async {
      final s = await pumpScreen(
        tester,
        builder: () => _receipts(3, unread: 2),
      );
      await tester.pumpAndSettle();
      expect(s.unreadCount.count, 2);

      await tester.tap(find.text('Notice 1'));
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('notification-detail')), findsOneWidget);
      expect(find.text('Message 1'), findsOneWidget);
      expect(find.textContaining("O'qilgan ·"), findsOneWidget);
      expect(s.unreadCount.count, 1);

      await tester.pageBack();
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('unread-dot-r1')), findsNothing);
      expect(find.byKey(const Key('unread-dot-r2')), findsOneWidget);
      expect(find.text("1 ta o'qilmagan"), findsOneWidget);
    });

    testWidgets('mark-as-read failure shows a message and keeps unread', (
      tester,
    ) async {
      final s = await pumpScreen(
        tester,
        builder: () => _receipts(1, unread: 1),
      );
      await tester.pumpAndSettle();
      s.backend.failMarkRead = true;

      await tester.tap(find.text('Notice 1'));
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('mark-read-error')), findsOneWidget);
      expect(find.text("O'qilmagan"), findsOneWidget);
      expect(s.unreadCount.count, 1);
    });
  });

  group('Dashboard integration', () {
    testWidgets('badge shows unread count and updates after reading', (
      tester,
    ) async {
      final s = TestStack(notificationsBuilder: () => _receipts(4, unread: 3));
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

      expect(find.text('3'), findsNWidgets(2)); // AppBar badge + karta.
      expect(find.text("3 ta o'qilmagan bildirishnoma"), findsOneWidget);

      await tester.tap(find.byKey(const Key('notifications-button')));
      await tester.pumpAndSettle();
      await tester.tap(find.text('Notice 2'));
      await tester.pumpAndSettle();
      await tester.pageBack();
      await tester.pumpAndSettle();
      await tester.pageBack();
      await tester.pumpAndSettle();

      expect(find.text("2 ta o'qilmagan bildirishnoma"), findsOneWidget);
      expect(find.text('2'), findsNWidgets(2));
    });

    testWidgets('no badge when everything is read', (tester) async {
      final s = TestStack(notificationsBuilder: () => _receipts(2, unread: 0));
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
      expect(find.byKey(const Key('dashboard-unread-count')), findsNothing);
      expect(find.byKey(const Key('unread-badge-label')), findsNothing);
      expect(find.text("E'lonlar va xabarlar"), findsOneWidget);
    });
  });

  test('mock data is contract-shaped and paginates', () {
    final data = mockNotificationReceipts(DateTime(2026, 12, 1));
    expect(data.length, greaterThan(20));
    expect(data.where((e) => e['is_archived'] == true), isNotEmpty);
    expect(
      data
          .where((e) => e['is_archived'] == true)
          .every(
            (e) => e['title'] == 'Archived Announcement' && e['message'] == '',
          ),
      isTrue,
    );
    for (final e in data) {
      expect(NotificationItem.fromJson(e).id, isNotEmpty);
    }
  });
}
