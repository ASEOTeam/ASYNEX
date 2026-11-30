import 'package:flutter/foundation.dart';

import '../../../core/network/api_exception.dart';
import '../data/timetable_models.dart';
import '../data/timetable_repository.dart';

/// Tanlangan sana va shu kun jadvalining yuklanish holatini boshqaradi.
class TimetableController extends ChangeNotifier {
  TimetableController(this._repository, {DateTime Function()? clock})
    : _clock = clock ?? DateTime.now {
    _date = _dateOnly(_clock());
  }

  final TimetableRepository _repository;
  final DateTime Function() _clock;

  late DateTime _date;
  DailyTimetable? _timetable;
  String? _error;
  bool _loading = false;
  int _requestId = 0;
  bool _disposed = false;

  DateTime get date => _date;
  DailyTimetable? get timetable => _timetable;
  String? get error => _error;
  bool get isLoading => _loading;
  bool get isToday => _date == _dateOnly(_clock());

  Future<void> load() async {
    final requestId = ++_requestId;
    _loading = true;
    _error = null;
    _notify();

    try {
      final result = await _repository.fetchDay(_date);
      if (requestId != _requestId) return; // eski sana javobi — e'tiborsiz.
      _timetable = result;
    } on ApiException catch (e) {
      if (requestId != _requestId) return;
      _timetable = null;
      _error = e.message;
    } finally {
      if (requestId == _requestId) {
        _loading = false;
        _notify();
      }
    }
  }

  Future<void> selectDate(DateTime date) {
    _date = _dateOnly(date);
    _timetable = null;
    return load();
  }

  Future<void> nextDay() => selectDate(_date.add(const Duration(days: 1)));

  Future<void> previousDay() =>
      selectDate(_date.subtract(const Duration(days: 1)));

  Future<void> goToToday() => selectDate(_clock());

  static DateTime _dateOnly(DateTime d) => DateTime(d.year, d.month, d.day);

  void _notify() {
    if (!_disposed) notifyListeners();
  }

  @override
  void dispose() {
    _disposed = true;
    super.dispose();
  }
}
