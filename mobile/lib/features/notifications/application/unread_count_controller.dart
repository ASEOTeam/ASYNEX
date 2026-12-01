import 'package:flutter/foundation.dart';

import '../../../core/network/api_exception.dart';
import '../data/notifications_repository.dart';

/// Butun ilova bo'ylab umumiy "o'qilmagan bildirishnomalar" soni (badge).
///
/// Dashboard va Bildirishnomalar ekrani shu bitta obyektni tinglaydi, shuning
/// uchun bildirishnoma o'qilganda badge hamma joyda birdaniga yangilanadi.
class UnreadCountController extends ChangeNotifier {
  UnreadCountController(this._repository);

  final NotificationsRepository _repository;

  int? _count;
  int _requestId = 0;
  bool _disposed = false;

  /// `null` — hali yuklanmagan (yoki sessiya tugagan).
  int? get count => _count;

  /// Serverdan qayta oladi. Xatolikda oldingi qiymat saqlanadi — badge
  /// ikkinchi darajali ma'lumot, xato ekranini ko'rsatish shart emas.
  Future<void> refresh() async {
    final requestId = ++_requestId;
    try {
      final value = await _repository.fetchUnreadCount();
      if (requestId != _requestId) return; // keyinroq o'zgargan — eski javob.
      _set(value);
    } on ApiException {
      // e'tiborsiz: keyingi refreshda tiklanadi.
    }
  }

  /// Bitta bildirishnoma o'qildi — darhol kamaytiradi (server javobini
  /// kutmasdan). Kutilayotgan eski refresh javobi bekor qilinadi.
  void decrement() {
    _requestId++;
    final current = _count;
    if (current != null && current > 0) _set(current - 1);
  }

  /// Logout bo'lganda keyingi foydalanuvchiga eski son ko'rinmasligi uchun.
  void reset() {
    _requestId++;
    _set(null);
  }

  void _set(int? value) {
    if (_count == value) return;
    _count = value;
    if (!_disposed) notifyListeners();
  }

  @override
  void dispose() {
    _disposed = true;
    super.dispose();
  }
}
