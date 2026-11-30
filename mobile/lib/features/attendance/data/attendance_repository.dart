import '../../../core/network/api_client.dart';
import '../../timetable/data/timetable_repository.dart';
import 'attendance_models.dart';

/// Talabaning o'z davomat tarixi (`GET /me/attendance/`).
///
/// Talaba shaxsi JWT tokendan olinadi — `student_id` kabi parametrlar
/// yuborilmaydi (backend ularni `403` bilan rad etadi).
class AttendanceRepository {
  AttendanceRepository(this.api);

  final ApiClient api;

  /// [from] / [to] berilsa `date_from` / `date_to` (`YYYY-MM-DD`, ikkalasi ham
  /// kiritilgan) filtri qo'shiladi; berilmasa butun tarix qaytadi.
  Future<AttendanceHistory> fetchHistory({DateTime? from, DateTime? to}) async {
    final query = <String>[
      if (from != null) 'date_from=${TimetableRepository.formatApiDate(from)}',
      if (to != null) 'date_to=${TimetableRepository.formatApiDate(to)}',
    ];
    final path = query.isEmpty
        ? '/me/attendance/'
        : '/me/attendance/?${query.join('&')}';
    return AttendanceHistory.fromJson(await api.get(path));
  }
}
