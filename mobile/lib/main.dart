import 'package:flutter/material.dart';

import 'app.dart';
import 'core/config/app_config.dart';
import 'core/network/api_client.dart';
import 'core/network/mock_backend.dart';
import 'features/attendance/data/attendance_repository.dart';
import 'features/auth/application/auth_controller.dart';
import 'features/auth/data/auth_repository.dart';
import 'features/auth/data/token_storage.dart';
import 'features/grades/data/grades_repository.dart';
import 'features/notifications/data/notifications_repository.dart';
import 'features/push/application/push_controller.dart';
import 'features/push/data/device_repository.dart';
import 'features/push/data/firebase_push_messaging.dart';
import 'features/timetable/data/timetable_repository.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  // Firebase (FCM). Sozlanmagan bo'lsa `null` — ilova push'siz ishlaydi.
  final pushMessaging = await initializeFirebasePush();

  final config = AppConfig.fromEnvironment();
  final TokenStorage tokenStorage = config.useMockApi
      ? InMemoryTokenStorage()
      : SecureTokenStorage();

  final api = ApiClient(
    baseUrl: config.apiBaseUrl,
    tokenStorage: tokenStorage,
    httpClient: config.useMockApi ? MockBackend().client : null,
  );
  final controller = AuthController(
    AuthRepository(api: api, tokenStorage: tokenStorage),
  );
  api.onSessionExpired = controller.handleSessionExpired;

  final push = PushController(
    messaging: pushMessaging,
    devices: DeviceRepository(api),
    auth: controller,
  );
  // Logout'dan oldin qurilma backendda o'chiriladi (token hali amal qiladi).
  controller.onBeforeLogout = push.unregister;

  runApp(
    AsynexApp(
      controller: controller,
      timetableRepository: TimetableRepository(api),
      attendanceRepository: AttendanceRepository(api),
      gradesRepository: GradesRepository(api),
      notificationsRepository: NotificationsRepository(api),
      push: push,
    ),
  );
  push.start();
  controller.bootstrap();
}
