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
import 'features/timetable/data/timetable_repository.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();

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

  runApp(
    AsynexApp(
      controller: controller,
      timetableRepository: TimetableRepository(api),
      attendanceRepository: AttendanceRepository(api),
      gradesRepository: GradesRepository(api),
      notificationsRepository: NotificationsRepository(api),
    ),
  );
  controller.bootstrap();
}
