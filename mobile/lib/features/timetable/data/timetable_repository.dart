import '../../../core/network/api_client.dart';
import 'timetable_models.dart';

/// Talabaning kunlik dars jadvali (`GET /me/timetable/?date=YYYY-MM-DD`).
/// Talaba shaxsi JWT tokendan olinadi — so'rovga ID qo'shilmaydi.
class TimetableRepository {
  TimetableRepository(this.api);

  final ApiClient api;

  Future<DailyTimetable> fetchDay(DateTime date) async {
    final json = await api.get('/me/timetable/?date=${formatApiDate(date)}');
    return DailyTimetable.fromJson(json);
  }

  /// `DateTime` → `YYYY-MM-DD`
  static String formatApiDate(DateTime date) {
    String two(int v) => v.toString().padLeft(2, '0');
    return '${date.year.toString().padLeft(4, '0')}-${two(date.month)}-${two(date.day)}';
  }
}
