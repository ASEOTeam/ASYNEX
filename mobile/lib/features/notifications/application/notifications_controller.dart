import 'package:flutter/foundation.dart';

import '../../../core/network/api_exception.dart';
import '../data/notification_target.dart';
import '../data/notifications_models.dart';
import '../data/notifications_repository.dart';
import 'unread_count_controller.dart';

/// Bildirishnomalar ro'yxati: birinchi sahifa, pagination, pull-to-refresh va
/// o'qilgan deb belgilash.
class NotificationsController extends ChangeNotifier {
  NotificationsController(
    this._repository,
    this._unreadCount, {
    this.pageSize = NotificationsRepository.defaultPageSize,
  });

  final NotificationsRepository _repository;
  final UnreadCountController _unreadCount;
  final int pageSize;

  List<NotificationItem> _items = const [];
  int _page = 0;
  bool _hasMore = false;
  bool _loading = false;
  bool _loadingMore = false;
  bool _loaded = false;
  String? _error;
  String? _loadMoreError;
  int _requestId = 0;
  final Set<String> _marking = {};
  bool _disposed = false;

  List<NotificationItem> get items => _items;
  bool get hasMore => _hasMore;
  bool get isLoading => _loading;
  bool get isLoadingMore => _loadingMore;

  /// Kamida bir marta muvaffaqiyatli yuklanganmi (bo'sh holatni ajratish uchun).
  bool get hasLoaded => _loaded;

  /// Birinchi sahifani (qayta) yuklashdagi xato.
  String? get error => _error;

  /// Keyingi sahifani yuklashdagi xato (ro'yxat saqlanadi).
  String? get loadMoreError => _loadMoreError;

  NotificationItem? itemById(String id) {
    for (final item in _items) {
      if (item.id == id) return item;
    }
    return null;
  }

  /// Birinchi sahifani yuklaydi va badge sonini ham serverdan yangilaydi.
  /// Xatolikda avvalgi ro'yxat saqlanadi (agar bo'lsa).
  Future<void> refresh() async {
    final requestId = ++_requestId;
    _loading = true;
    _loadingMore = false;
    _error = null;
    _loadMoreError = null;
    _notify();

    final badge = _unreadCount.refresh();
    try {
      final page = await _repository.fetchPage(page: 1, pageSize: pageSize);
      if (requestId != _requestId) return;
      _items = page.items;
      _page = 1;
      _hasMore = page.hasNext;
      _loaded = true;
    } on ApiException catch (e) {
      if (requestId != _requestId) return;
      _error = e.message;
    } finally {
      if (requestId == _requestId) {
        _loading = false;
        _notify();
      }
    }
    await badge;
  }

  /// Keyingi sahifa. Ro'yxat oxiriga yaqinlashganda chaqiriladi.
  Future<void> loadMore() async {
    if (!_hasMore || _loading || _loadingMore) return;
    final requestId = _requestId;
    _loadingMore = true;
    _loadMoreError = null;
    _notify();

    try {
      final page = await _repository.fetchPage(
        page: _page + 1,
        pageSize: pageSize,
      );
      if (requestId != _requestId) return; // orada refresh bo'ldi.
      // Sahifalar orasida yangi bildirishnoma kelsa, elementlar siljib
      // takrorlanishi mumkin — id bo'yicha filtrlaymiz.
      final seen = _items.map((e) => e.id).toSet();
      _items = [..._items, ...page.items.where((e) => seen.add(e.id))];
      _page += 1;
      _hasMore = page.hasNext;
    } on ApiException catch (e) {
      if (requestId != _requestId) return;
      _loadMoreError = e.message;
    } finally {
      if (requestId == _requestId) {
        _loadingMore = false;
        _notify();
      }
    }
  }

  /// [target] ga mos elementni qidiradi: avval yuklanganlar orasidan, keyin
  /// ko'pi bilan [maxExtraPages] ta keyingi sahifani yuklab. Topilmasa `null`.
  /// [refresh] tugagandan keyin chaqirilishi kerak.
  Future<NotificationItem?> locate(
    NotificationTarget target, {
    int maxExtraPages = 5,
  }) async {
    NotificationItem? find() {
      for (final item in _items) {
        if (target.matches(item)) return item;
      }
      return null;
    }

    var found = find();
    var loaded = 0;
    while (found == null &&
        _hasMore &&
        _loadMoreError == null &&
        loaded < maxExtraPages) {
      await loadMore();
      loaded++;
      found = find();
    }
    return found;
  }

  /// O'qilmagan bildirishnomani o'qilgan deb belgilaydi.
  /// Muvaffaqiyatli bo'lsa (yoki allaqachon o'qilgan bo'lsa) `true`.
  Future<bool> markAsRead(String id) async {
    final item = itemById(id);
    if (item == null) return false;
    if (item.isRead) return true;
    if (!_marking.add(id)) return true; // allaqachon yuborilmoqda.

    try {
      final updated = await _repository.markAsRead(id);
      _replace(updated.isRead ? updated : item.copyWith(isRead: true));
      _unreadCount.decrement();
      // Aniq sonni serverdan ham olamiz (boshqa qurilmada o'qilgan bo'lishi mumkin).
      _unreadCount.refresh();
      return true;
    } on ApiException {
      return false;
    } finally {
      _marking.remove(id);
    }
  }

  void _replace(NotificationItem updated) {
    _items = [for (final e in _items) e.id == updated.id ? updated : e];
    _notify();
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
