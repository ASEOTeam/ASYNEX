import 'package:flutter/foundation.dart';

import '../../../core/network/api_exception.dart';
import '../data/grades_models.dart';
import '../data/grades_repository.dart';

/// Tanlangan semestr va baholar yuklanish holatini boshqaradi.
///
/// Alohida semestrlar API si yo'q, shuning uchun tanlov ro'yxati filtrsiz
/// (barcha semestrlar) javobdagi `academic_term_id` / `academic_term_name`
/// dan olinadi va semestr tanlanganda saqlanib qoladi.
class GradesController extends ChangeNotifier {
  GradesController(this._repository);

  final GradesRepository _repository;

  String? _termId;
  List<AcademicTermOption> _terms = const [];
  GradesOverview? _overview;
  String? _error;
  bool _loading = false;
  int _requestId = 0;
  bool _disposed = false;

  /// `null` — barcha semestrlar.
  String? get selectedTermId => _termId;
  List<AcademicTermOption> get terms => _terms;
  GradesOverview? get overview => _overview;
  String? get error => _error;
  bool get isLoading => _loading;

  Future<void> load() async {
    final requestId = ++_requestId;
    final termId = _termId;
    _loading = true;
    _error = null;
    _notify();

    try {
      final result = await _repository.fetchGrades(academicTermId: termId);
      if (requestId != _requestId) return; // eski filtr javobi — e'tiborsiz.
      _overview = result;
      if (termId == null) _terms = result.terms;
    } on ApiException catch (e) {
      if (requestId != _requestId) return;
      _overview = null;
      _error = e.message;
    } finally {
      if (requestId == _requestId) {
        _loading = false;
        _notify();
      }
    }
  }

  /// `null` — barcha semestrlarga qaytish.
  Future<void> selectTerm(String? termId) {
    if (termId == _termId && _overview != null) return Future.value();
    _termId = termId;
    _overview = null;
    return load();
  }

  void _notify() {
    if (!_disposed) notifyListeners();
  }

  @override
  void dispose() {
    _disposed = true;
    super.dispose();
  }
}
