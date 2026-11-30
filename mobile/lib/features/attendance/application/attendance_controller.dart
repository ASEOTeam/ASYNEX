import 'package:flutter/foundation.dart';

import '../../../core/network/api_exception.dart';
import '../data/attendance_models.dart';
import '../data/attendance_repository.dart';

/// Davr filtri — backenddagi `date_from` / `date_to` parametrlariga aylanadi.
enum AttendancePeriod {
  all('Barchasi'),
  last7Days('7 kun'),
  last30Days('30 kun'),
  custom('Oraliq');

  const AttendancePeriod(this.label);

  final String label;
}

/// Tanlangan davr va shu davrdagi davomat tarixining yuklanish holati.
class AttendanceController extends ChangeNotifier {
  AttendanceController(this._repository, {DateTime Function()? clock})
    : _clock = clock ?? DateTime.now;

  final AttendanceRepository _repository;
  final DateTime Function() _clock;

  AttendancePeriod _period = AttendancePeriod.all;
  DateTime? _customFrom;
  DateTime? _customTo;
  AttendanceHistory? _history;
  String? _error;
  bool _loading = false;
  int _requestId = 0;
  bool _disposed = false;

  AttendancePeriod get period => _period;
  AttendanceHistory? get history => _history;
  String? get error => _error;
  bool get isLoading => _loading;

  /// Joriy filtr bo'yicha so'rovga ketadigan sana oralig'i (ikkalasi ham kiritilgan).
  DateTime? get from => switch (_period) {
    AttendancePeriod.all => null,
    AttendancePeriod.last7Days => _today.subtract(const Duration(days: 6)),
    AttendancePeriod.last30Days => _today.subtract(const Duration(days: 29)),
    AttendancePeriod.custom => _customFrom,
  };

  DateTime? get to => switch (_period) {
    AttendancePeriod.all => null,
    AttendancePeriod.custom => _customTo,
    _ => _today,
  };

  DateTime get _today {
    final now = _clock();
    return DateTime(now.year, now.month, now.day);
  }

  Future<void> load() async {
    final requestId = ++_requestId;
    _loading = true;
    _error = null;
    _notify();

    try {
      final result = await _repository.fetchHistory(from: from, to: to);
      if (requestId != _requestId) return; // eski filtr javobi — e'tiborsiz.
      _history = result;
    } on ApiException catch (e) {
      if (requestId != _requestId) return;
      _history = null;
      _error = e.message;
    } finally {
      if (requestId == _requestId) {
        _loading = false;
        _notify();
      }
    }
  }

  /// `all`, `last7Days`, `last30Days` uchun. Oraliq uchun [selectRange].
  Future<void> selectPeriod(AttendancePeriod period) {
    assert(period != AttendancePeriod.custom, 'selectRange dan foydalaning');
    _period = period;
    _history = null;
    return load();
  }

  Future<void> selectRange(DateTime from, DateTime to) {
    final a = DateTime(from.year, from.month, from.day);
    final b = DateTime(to.year, to.month, to.day);
    _customFrom = a.isAfter(b) ? b : a;
    _customTo = a.isAfter(b) ? a : b;
    _period = AttendancePeriod.custom;
    _history = null;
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
