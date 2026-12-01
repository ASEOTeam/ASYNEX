import 'package:asynex_mobile/core/network/api_client.dart';
import 'package:asynex_mobile/core/network/mock_backend.dart';
import 'package:asynex_mobile/features/attendance/data/attendance_repository.dart';
import 'package:asynex_mobile/features/auth/application/auth_controller.dart';
import 'package:asynex_mobile/features/auth/data/auth_repository.dart';
import 'package:asynex_mobile/features/auth/data/token_storage.dart';
import 'package:asynex_mobile/features/grades/data/grades_repository.dart';
import 'package:asynex_mobile/features/notifications/application/unread_count_controller.dart';
import 'package:asynex_mobile/features/notifications/data/notifications_repository.dart';
import 'package:asynex_mobile/features/push/data/device_repository.dart';
import 'package:asynex_mobile/features/timetable/data/timetable_repository.dart';

/// Testlar uchun to'liq stack: MockBackend → ApiClient → Repository → Controller.
class TestStack {
  TestStack({
    Duration latency = Duration.zero,
    Map<String, dynamic>? Function(DateTime date)? timetableBuilder,
    List<Map<String, dynamic>>? Function()? attendanceBuilder,
    List<Map<String, dynamic>>? Function()? gradesBuilder,
    List<Map<String, dynamic>>? Function()? notificationsBuilder,
  }) : backend = MockBackend(
         latency: latency,
         timetableBuilder: timetableBuilder,
         attendanceBuilder: attendanceBuilder,
         gradesBuilder: gradesBuilder,
         notificationsBuilder: notificationsBuilder,
       ),
       storage = InMemoryTokenStorage() {
    api = ApiClient(
      baseUrl: 'http://test.local/api/v1',
      tokenStorage: storage,
      httpClient: backend.client,
    );
    repository = AuthRepository(api: api, tokenStorage: storage);
    controller = AuthController(repository);
    timetable = TimetableRepository(api);
    attendance = AttendanceRepository(api);
    grades = GradesRepository(api);
    notifications = NotificationsRepository(api);
    unreadCount = UnreadCountController(notifications);
    devices = DeviceRepository(api);
    api.onSessionExpired = controller.handleSessionExpired;
  }

  final MockBackend backend;
  final InMemoryTokenStorage storage;
  late final ApiClient api;
  late final AuthRepository repository;
  late final AuthController controller;
  late final TimetableRepository timetable;
  late final AttendanceRepository attendance;
  late final GradesRepository grades;
  late final NotificationsRepository notifications;
  late final UnreadCountController unreadCount;
  late final DeviceRepository devices;
}

const validLoginId = 'STU2026500';
const validPassword = 'ValidStudentPassword!2026';
const pendingLoginId = 'STU2026101';
const activationCode = 'K9M4P7X2W8';
