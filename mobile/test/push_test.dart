import 'dart:async';

import 'package:asynex_mobile/app.dart';
import 'package:asynex_mobile/features/notifications/data/notification_target.dart';
import 'package:asynex_mobile/features/notifications/data/notifications_models.dart';
import 'package:asynex_mobile/features/push/application/push_controller.dart';
import 'package:asynex_mobile/features/push/data/firebase_push_messaging.dart';
import 'package:asynex_mobile/features/push/data/push_messaging.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'helpers.dart';

/// Firebase o'rniga ishlatiladigan soxta push xizmati.
class FakePushMessaging implements PushMessaging {
  FakePushMessaging({
    this.permissionResult = PushPermission.granted,
    this.token = 'fcm-token-1',
    this.initialMessage,
  });

  PushPermission permissionResult;
  String? token;
  PushMessage? initialMessage;
  int permissionRequests = 0;
  int tokenRequests = 0;

  final tokenRefresh = StreamController<String>.broadcast();
  final foreground = StreamController<PushMessage>.broadcast();
  final opened = StreamController<PushMessage>.broadcast();

  @override
  String get platform => 'android';

  @override
  Future<PushPermission> requestPermission() async {
    permissionRequests++;
    return permissionResult;
  }

  @override
  Future<String?> getToken() async {
    tokenRequests++;
    return token;
  }

  @override
  Stream<String> get onTokenRefresh => tokenRefresh.stream;

  @override
  Stream<PushMessage> get onForegroundMessage => foreground.stream;

  @override
  Stream<PushMessage> get onMessageOpenedApp => opened.stream;

  @override
  Future<PushMessage?> getInitialMessage() async => initialMessage;
}

Map<String, dynamic> _receipt(
  int i, {
  bool read = false,
  bool archived = false,
}) => {
  'id': 'r$i',
  'notification_id': 'n$i',
  'announcement_id': 'a$i',
  'announcement_status': archived ? 'archived' : 'published',
  'is_archived': archived,
  'department_code': 'CE',
  'department_name': 'Computer Engineering',
  'title': archived ? 'Archived Announcement' : 'Notice $i',
  'message': archived ? '' : 'Message $i',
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

/// Backend `fcm.py` yuboradigan xabar ko'rinishi.
PushMessage _push(int i, {String? title}) => PushMessage.fromData(
  title: title ?? 'Notice $i',
  body: 'Message $i',
  data: {
    'type': 'announcement',
    'notification_id': 'n$i',
    'announcement_id': 'a$i',
  },
);

class _Env {
  _Env({
    FakePushMessaging? messaging,
    List<Map<String, dynamic>>? Function()? notifications,
    bool noMessaging = false,
  }) : stack = TestStack(notificationsBuilder: notifications) {
    fake = noMessaging ? null : (messaging ?? FakePushMessaging());
    push = PushController(
      messaging: fake,
      devices: stack.devices,
      auth: stack.controller,
    );
    stack.controller.onBeforeLogout = push.unregister;
  }

  final TestStack stack;
  late final FakePushMessaging? fake;
  late final PushController push;

  Widget app() => AsynexApp(
    controller: stack.controller,
    timetableRepository: stack.timetable,
    attendanceRepository: stack.attendance,
    gradesRepository: stack.grades,
    notificationsRepository: stack.notifications,
    push: push,
  );
}

/// Asinxron ishlar (stream, HTTP mock) tugashi uchun.
Future<void> _settle() =>
    Future<void>.delayed(const Duration(milliseconds: 20));

void main() {
  group('PushMessage payload', () {
    test('reads ids from backend data payload', () {
      final m = _push(3);
      expect(m.type, 'announcement');
      expect(
        m.target,
        const NotificationTarget(notificationId: 'n3', announcementId: 'a3'),
      );
    });

    test('target is null when payload has no identifiers', () {
      final m = PushMessage.fromData(title: 'Hi', data: {'type': 'other'});
      expect(m.target, isNull);
    });

    test('non-string data values are stringified, nulls dropped', () {
      final m = PushMessage.fromData(
        data: {'notification_id': 42, 'announcement_id': null},
      );
      expect(m.data, {'notification_id': '42'});
      expect(m.target!.notificationId, '42');
    });

    test(
      'target matching prefers notification id, falls back to announcement',
      () {
        final item = NotificationItem.fromJson(_receipt(5));
        expect(
          const NotificationTarget(notificationId: 'n5').matches(item),
          isTrue,
        );
        expect(
          const NotificationTarget(
            notificationId: 'n6',
            announcementId: 'a5',
          ).matches(item),
          isFalse,
        );
        expect(
          const NotificationTarget(announcementId: 'a5').matches(item),
          isTrue,
        );
      },
    );
  });

  group('Firebase initialization', () {
    test('returns messaging when Firebase initializes on Android', () async {
      final fake = FakePushMessaging();
      var initCalls = 0;
      final result = await initializeFirebasePush(
        platform: TargetPlatform.android,
        initializeApp: () async => initCalls++,
        createMessaging: () => fake,
      );
      expect(result, same(fake));
      expect(initCalls, 1);
    });

    test('returns null (app keeps working) when Firebase fails', () async {
      final result = await initializeFirebasePush(
        platform: TargetPlatform.android,
        initializeApp: () async => throw Exception('no google-services.json'),
        createMessaging: FakePushMessaging.new,
      );
      expect(result, isNull);
    });

    test('is disabled on platforms without Firebase config (iOS)', () async {
      var initCalls = 0;
      final result = await initializeFirebasePush(
        platform: TargetPlatform.iOS,
        initializeApp: () async => initCalls++,
        createMessaging: FakePushMessaging.new,
      );
      expect(result, isNull);
      expect(initCalls, 0);
    });
  });

  group('Device registration', () {
    test('permission granted: token is registered once after login', () async {
      final env = _Env();
      await env.push.start();
      expect(env.fake!.permissionRequests, 0); // login'gacha so'ralmaydi.

      await env.stack.controller.login(validLoginId, validPassword);
      await env.push.syncRegistration();

      final backend = env.stack.backend;
      expect(env.push.permission, PushPermission.granted);
      expect(backend.deviceRegisterCalls, 1);
      expect(backend.devices, hasLength(1));
      expect(backend.devices.single.fcmToken, 'fcm-token-1');
      expect(backend.devices.single.platform, 'android');
      expect(backend.devices.single.isActive, isTrue);
      expect(env.push.deviceId, backend.devices.single.id);
    });

    test('permission denied: nothing is registered', () async {
      final env = _Env(
        messaging: FakePushMessaging(permissionResult: PushPermission.denied),
      );
      await env.push.start();
      await env.stack.controller.login(validLoginId, validPassword);
      await env.push.syncRegistration();

      expect(env.push.permission, PushPermission.denied);
      expect(env.fake!.tokenRequests, 0);
      expect(env.stack.backend.deviceRegisterCalls, 0);
      expect(env.push.deviceId, isNull);
    });

    test('no token available: nothing is registered', () async {
      final env = _Env(messaging: FakePushMessaging(token: null));
      await env.push.start();
      await env.stack.controller.login(validLoginId, validPassword);
      await env.push.syncRegistration();
      expect(env.stack.backend.deviceRegisterCalls, 0);
    });

    test('repeated syncs do not send duplicate registrations', () async {
      final env = _Env();
      await env.push.start();
      await env.stack.controller.login(validLoginId, validPassword);
      await Future.wait([
        env.push.syncRegistration(),
        env.push.syncRegistration(),
      ]);
      await env.push.syncRegistration();
      expect(env.stack.backend.deviceRegisterCalls, 1);
      expect(env.stack.backend.devices, hasLength(1));
    });

    test('token refresh registers the new token', () async {
      final env = _Env();
      await env.push.start();
      await env.stack.controller.login(validLoginId, validPassword);
      await env.push.syncRegistration();

      env.fake!.tokenRefresh.add('fcm-token-2');
      await _settle();
      await _settle();

      final backend = env.stack.backend;
      expect(backend.deviceRegisterCalls, 2);
      expect(backend.devices.map((d) => d.fcmToken), contains('fcm-token-2'));
      expect(env.push.deviceId, backend.devices.last.id);

      // Xuddi shu token yana kelsa — qayta yuborilmaydi.
      env.fake!.tokenRefresh.add('fcm-token-2');
      await _settle();
      await _settle();
      expect(backend.deviceRegisterCalls, 2);
    });

    test('token refresh is ignored while logged out', () async {
      final env = _Env();
      await env.push.start();
      env.stack.controller.handleSessionExpired(); // hali login qilinmagan
      env.fake!.tokenRefresh.add('fcm-token-2');
      await _settle();
      expect(env.stack.backend.deviceRegisterCalls, 0);
    });

    test('registration error is kept and retried on next sync', () async {
      final env = _Env();
      env.stack.backend.failDeviceRegister = true;
      await env.push.start();
      await env.stack.controller.login(validLoginId, validPassword);
      await env.push.syncRegistration();
      expect(env.push.deviceId, isNull);
      expect(env.push.lastError, isNotNull);

      env.stack.backend.failDeviceRegister = false;
      await env.push.syncRegistration();
      expect(env.push.deviceId, isNotNull);
      expect(env.push.lastError, isNull);
      expect(env.stack.backend.devices.single.isActive, isTrue);
    });

    test('logout deactivates the device; next login reactivates it', () async {
      final env = _Env();
      await env.push.start();
      await env.stack.controller.login(validLoginId, validPassword);
      await env.push.syncRegistration();
      final backend = env.stack.backend;
      expect(backend.devices.single.isActive, isTrue);

      await env.stack.controller.logout();
      expect(backend.devices.single.isActive, isFalse);
      expect(env.push.deviceId, isNull);
      expect(await env.stack.storage.read(), isNull);

      await env.stack.controller.login(validLoginId, validPassword);
      await env.push.syncRegistration();
      // Backend token bo'yicha upsert qiladi — yangi yozuv paydo bo'lmaydi.
      expect(backend.devices, hasLength(1));
      expect(backend.devices.single.isActive, isTrue);
    });

    test('logout still succeeds when device deactivation fails', () async {
      final env = _Env();
      await env.push.start();
      await env.stack.controller.login(validLoginId, validPassword);
      await env.push.syncRegistration();
      env.stack.backend.devices.clear(); // DELETE → 404

      await env.stack.controller.logout();
      expect(await env.stack.storage.read(), isNull);
      expect(env.push.deviceId, isNull);
    });

    test('without Firebase the controller is a no-op', () async {
      final env = _Env(noMessaging: true);
      await env.push.start();
      await env.stack.controller.login(validLoginId, validPassword);
      await env.push.syncRegistration();
      expect(env.push.isAvailable, isFalse);
      expect(env.stack.backend.deviceRegisterCalls, 0);
      await env.stack.controller.logout();
    });

    test('ApiClient.delete handles 204 No Content', () async {
      final s = TestStack();
      await s.repository.login(loginId: validLoginId, password: validPassword);
      final device = await s.devices.register(
        fcmToken: 'abc',
        platform: 'android',
      );
      await s.devices.deactivate(device.id);
      expect(s.backend.devices.single.isActive, isFalse);
    });
  });

  group('Notification taps', () {
    test('tap while app was terminated is queued until handled', () async {
      final env = _Env(messaging: FakePushMessaging(initialMessage: _push(2)));
      await env.push.start();
      expect(env.push.pendingOpen?.target?.notificationId, 'n2');
      expect(env.push.takePendingOpen(), isNotNull);
      expect(env.push.pendingOpen, isNull);
    });

    testWidgets('background tap opens the matching notification', (
      tester,
    ) async {
      final env = _Env(notifications: () => _receipts(5, unread: 3));
      await tester.runAsync(() async {
        await env.stack.controller.login(validLoginId, validPassword);
        await env.push.start();
      });
      await tester.pumpWidget(env.app());
      await tester.pumpAndSettle();
      expect(find.text('3'), findsNWidgets(2)); // badge

      await tester.runAsync(() async {
        env.fake!.opened.add(_push(2));
        await _settle();
      });
      await tester.pumpAndSettle();

      expect(find.byKey(const Key('notification-detail')), findsOneWidget);
      expect(find.byKey(const Key('detail-title')), findsOneWidget);
      expect(find.text('Notice 2'), findsWidgets);
      // Ochilganda o'qilgan deb belgilandi va badge kamaydi.
      expect(find.text("O'qilmagan"), findsNothing);

      await tester.pageBack();
      await tester.pumpAndSettle();
      expect(find.text('Bildirishnomalar'), findsOneWidget);
      await tester.pageBack();
      await tester.pumpAndSettle();
      expect(find.text('2'), findsNWidgets(2));
    });

    testWidgets('terminated-app tap opens after session is restored', (
      tester,
    ) async {
      final env = _Env(
        messaging: FakePushMessaging(initialMessage: _push(4)),
        notifications: () => _receipts(5),
      );
      // Avvalgi sessiya tokenlari saqlangan (ilova yopiq edi).
      await tester.runAsync(
        () => env.stack.repository.login(
          loginId: validLoginId,
          password: validPassword,
        ),
      );
      await tester.pumpWidget(env.app());
      await tester.runAsync(env.push.start);
      await tester.pump();
      expect(find.byKey(const Key('notification-detail')), findsNothing);

      await tester.runAsync(env.stack.controller.bootstrap);
      await tester.pumpAndSettle();

      expect(find.byKey(const Key('notification-detail')), findsOneWidget);
      expect(find.text('Notice 4'), findsWidgets);
      expect(env.push.pendingOpen, isNull);
    });

    testWidgets('tap before login opens after the student logs in', (
      tester,
    ) async {
      final env = _Env(
        messaging: FakePushMessaging(initialMessage: _push(1)),
        notifications: () => _receipts(3),
      );
      await tester.pumpWidget(env.app());
      await tester.runAsync(() async {
        await env.push.start();
        await env.stack.controller.bootstrap(); // token yo'q → login ekrani
      });
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('notification-detail')), findsNothing);

      await tester.runAsync(
        () => env.stack.controller.login(validLoginId, validPassword),
      );
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('notification-detail')), findsOneWidget);
      expect(find.text('Notice 1'), findsWidgets);
    });

    testWidgets('finds a notification that is on a later page', (tester) async {
      final env = _Env(notifications: () => _receipts(45, unread: 0));
      await tester.runAsync(
        () => env.stack.controller.login(validLoginId, validPassword),
      );
      await tester.pumpWidget(env.app());
      await tester.pumpAndSettle();

      env.push.openFromNotification(_push(43));
      await tester.pumpAndSettle();

      expect(find.byKey(const Key('notification-detail')), findsOneWidget);
      expect(find.text('Notice 43'), findsWidgets);
      expect(
        env.stack.backend.notificationPagesRequested,
        containsAll([1, 2, 3]),
      );
    });

    testWidgets('archived announcement opens with archived notice', (
      tester,
    ) async {
      final env = _Env(
        notifications: () => [_receipt(1), _receipt(2, archived: true)],
      );
      await tester.runAsync(
        () => env.stack.controller.login(validLoginId, validPassword),
      );
      await tester.pumpWidget(env.app());
      await tester.pumpAndSettle();

      env.push.openFromNotification(_push(2, title: 'Original title'));
      await tester.pumpAndSettle();

      expect(find.byKey(const Key('detail-archived')), findsOneWidget);
      expect(find.text('Archived Announcement'), findsOneWidget);
    });

    testWidgets('unknown notification shows a message on the inbox', (
      tester,
    ) async {
      final env = _Env(notifications: () => _receipts(3));
      await tester.runAsync(
        () => env.stack.controller.login(validLoginId, validPassword),
      );
      await tester.pumpWidget(env.app());
      await tester.pumpAndSettle();

      env.push.openFromNotification(_push(99));
      await tester.pumpAndSettle();

      expect(find.byKey(const Key('notification-detail')), findsNothing);
      expect(find.byKey(const Key('push-target-not-found')), findsOneWidget);
      expect(find.text('Notice 1'), findsOneWidget); // inbox ko'rinib turibdi
    });
  });

  group('Foreground notifications', () {
    testWidgets('shows an in-app banner, refreshes badge, opens on tap', (
      tester,
    ) async {
      final env = _Env(notifications: () => _receipts(3, unread: 1));
      await tester.runAsync(() async {
        await env.stack.controller.login(validLoginId, validPassword);
        await env.push.start();
      });
      await tester.pumpWidget(env.app());
      await tester.pumpAndSettle();
      expect(find.text('1'), findsNWidgets(2));

      // Backendda yangi e'lon paydo bo'ldi va push keldi.
      env.stack.backend.addNotification({
        ..._receipt(7),
        'title': 'Imtihon jadvali',
      });
      await tester.runAsync(() async {
        env.fake!.foreground.add(_push(7, title: 'Imtihon jadvali'));
        await _settle();
      });
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 500));

      expect(find.byKey(const Key('push-foreground-snackbar')), findsOneWidget);
      expect(find.text('Imtihon jadvali'), findsOneWidget);
      expect(find.text('2'), findsNWidgets(2)); // badge yangilandi

      await tester.tap(find.text("Ko'rish"));
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('notification-detail')), findsOneWidget);
      expect(find.text('Imtihon jadvali'), findsWidgets);
    });

    testWidgets('foreground message without title uses a fallback', (
      tester,
    ) async {
      final env = _Env(notifications: () => _receipts(1));
      await tester.runAsync(() async {
        await env.stack.controller.login(validLoginId, validPassword);
        await env.push.start();
      });
      await tester.pumpWidget(env.app());
      await tester.pumpAndSettle();

      await tester.runAsync(() async {
        env.fake!.foreground.add(PushMessage.fromData(data: {'type': 'x'}));
        await _settle();
      });
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 500));
      expect(find.text('Yangi bildirishnoma'), findsOneWidget);
    });

    testWidgets('foreground message is ignored when logged out', (
      tester,
    ) async {
      final env = _Env();
      await tester.pumpWidget(env.app());
      await tester.runAsync(() async {
        await env.push.start();
        await env.stack.controller.bootstrap();
      });
      await tester.pumpAndSettle();

      await tester.runAsync(() async {
        env.fake!.foreground.add(_push(1));
        await _settle();
      });
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 500));
      expect(find.byKey(const Key('push-foreground-snackbar')), findsNothing);
    });
  });

  testWidgets('logout from dashboard deactivates the device', (tester) async {
    final env = _Env(notifications: () => _receipts(1));
    await tester.runAsync(() async {
      await env.stack.controller.login(validLoginId, validPassword);
      await env.push.start();
      await env.push.syncRegistration();
    });
    await tester.pumpWidget(env.app());
    await tester.pumpAndSettle();
    expect(env.stack.backend.devices.single.isActive, isTrue);

    await tester.tap(find.byTooltip('Chiqish'));
    await tester.pumpAndSettle();

    expect(env.stack.backend.devices.single.isActive, isFalse);
    expect(find.byKey(const Key('notification-detail')), findsNothing);
  });
}
