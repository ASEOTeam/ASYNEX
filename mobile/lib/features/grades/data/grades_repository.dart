import '../../../core/network/api_client.dart';
import 'grades_models.dart';

/// Talabaning o'z baholari (`GET /me/grades/`).
///
/// Talaba shaxsi JWT tokendan olinadi — `student_id` kabi parametrlar
/// yuborilmaydi (backend ularni `403` bilan rad etadi).
class GradesRepository {
  GradesRepository(this.api);

  final ApiClient api;

  /// [academicTermId] berilsa `?academic_term=<id>` filtri qo'shiladi.
  Future<GradesOverview> fetchGrades({String? academicTermId}) async {
    final path = academicTermId == null
        ? '/me/grades/'
        : '/me/grades/?academic_term=${Uri.encodeQueryComponent(academicTermId)}';
    return GradesOverview.fromJson(await api.get(path));
  }
}
