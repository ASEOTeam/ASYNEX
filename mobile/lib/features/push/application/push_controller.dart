import 'dart:async';

import 'package:flutter/foundation.dart';

import '../../../core/network/api_exception.dart';
import '../../auth/application/auth_controller.dart';
import '../data/device_repository.dart';
import '../data/push_messaging.dart';

/// Push-bildirishnomalar hayot sikli:
///
/// - Talaba tizimga kirganda: ruxsat so'raladi → FCM token olinadi →
///   `POST /me/devices/` bilan backendga yoziladi.
/// - FCM token yangilansa — yangi token ham yoziladi.
/// - Logout'dan oldin [unregister] — `DELETE /me/devices/{id}/` (shu qurilmaga
///   chiqib ketgan foydalanuvchining e'lonlari kelmasligi uchun).
/// - Ilova ochiq paytda kelgan xabarlar [foregroundMessages] orqali UI ga
///   uzatiladi; bosilgan bildirishnoma [pendingOpen] da navbat kutadi.
///
/// [messaging] `null` bo'lsa (Firebase sozlanmagan) — hech narsa qilmaydi.
class PushController extends ChangeNotifier {
  PushController({
    required PushMessaging? messaging,
    required DeviceRepository devices,
    required AuthController auth,
  }) : _messaging = messaging, // ignore: prefer_initializing_formals
       _devices = devices, // ignore: prefer_initializing_formals
       _auth = auth; // ignore: prefer_initializing_formals

  final PushMessaging? _messaging;
  final DeviceRepository _devices;
  final AuthController _auth;

  final _foreground = StreamController<PushMessage>.broadcast();
  final List<StreamSubscription<Object?>> _subscriptions = [];

  PushPermission? _permission;
  String? _deviceId;
  String? _registeredToken;
  String? _lastError;
  PushMessage? _pendingOpen;
  Future<void>? _syncInFlight;
  bool _started = false;
  bool _disposed = false;
  bool _wasAuthenticated = false;

  bool get isAvailable => _messaging != null;

  /// Oxirgi so'ralgan ruxsat holati (`null` — hali so'ralmagan).
  PushPermission? get permission => _permission;

  /// Backenddagi qurilma ID si (ro'yxatdan o'tgan bo'lsa).
  String? get deviceId => _deviceId;

  /// Qurilmani ro'yxatdan o'tkazishdagi oxirgi xato (diagnostika uchun).
  String? get lastError => _lastError;

  /// Ilova ochiq turganda kelgan xabarlar.
  Stream<PushMessage> get foregroundMessages => _foreground.stream;

  /// Bosilgan, lekin hali ochilmagan bildirishnoma (masalan, ilova yopiq
  /// edi va sessiya hali tiklanmagan).
  PushMessage? get pendingOpen => _pendingOpen;

  /// Navbatdagi bosilgan xabarni oladi va navbatni tozalaydi.
  PushMessage? takePendingOpen() {
    final message = _pendingOpen;
    _pendingOpen = null;
    return message;
  }

  /// Bir marta, ilova ishga tushganda chaqiriladi.
  Future<void> start() async {
    final messaging = _messaging;
    if (messaging == null || _started) return;
    _started = true;

    _subscriptions
      ..add(messaging.onForegroundMessage.listen(_onForeground))
      ..add(messaging.onMessageOpenedApp.listen(_onOpened))
      ..add(messaging.onTokenRefresh.listen(_onTokenRefresh));
    _auth.addListener(_onAuthChanged);

    // Ilova yopiq turganda bildirishnoma bosilib ochilgan bo'lsa.
    try {
      final initial = await messaging.getInitialMessage();
      if (initial != null) _onOpened(initial);
    } catch (e) {
      debugPrint('Boshlang\'ich push xabarni o\'qib bo\'lmadi: $e');
    }

    _onAuthChanged();
  }

  void _onAuthChanged() {
    final authenticated = _auth.status == AuthStatus.authenticated;
    if (authenticated && !_wasAuthenticated) {
      _wasAuthenticated = true;
      unawaited(syncRegistration());
    } else if (!authenticated && _auth.status != AuthStatus.unknown) {
      _wasAuthenticated = false;
      // Sessiya tugadi (logout yoki token muddati). Keyingi login'da token
      // qayta yoziladi — backend uni yangi foydalanuvchiga biriktiradi.
      _deviceId = null;
      _registeredToken = null;
    }
  }

  /// Ruxsat so'raydi va tokenni backendga yozadi. Bir vaqtda faqat bittasi.
  Future<void> syncRegistration() {
    if (_messaging == null) return Future.value();
    return _syncInFlight ??= _sync().whenComplete(() => _syncInFlight = null);
  }

  Future<void> _sync() async {
    final messaging = _messaging!;
    _permission = await messaging.requestPermission();
    _notify();
    if (_permission == PushPermission.denied) return;

    final token = await messaging.getToken();
    if (token == null || token.isEmpty) return;
    await _register(token);
  }

  Future<void> _onTokenRefresh(String token) async {
    if (_auth.status != AuthStatus.authenticated) return;
    if (_permission == PushPermission.denied || token.isEmpty) return;
    // Agar hozir sinxronizatsiya ketayotgan bo'lsa, uni kutamiz.
    await _syncInFlight;
    await _register(token);
  }

  Future<void> _register(String token) async {
    // Shu sessiyada shu token allaqachon yozilgan — qayta so'rov yubormaymiz.
    if (token == _registeredToken && _deviceId != null) return;
    if (_auth.status != AuthStatus.authenticated) return;
    try {
      final device = await _devices.register(
        fcmToken: token,
        platform: _messaging!.platform,
      );
      _deviceId = device.id;
      _registeredToken = token;
      _lastError = null;
    } on ApiException catch (e) {
      _lastError = e.message;
    }
    _notify();
  }

  /// Logout'dan oldin chaqiriladi (tokenlar hali o'chirilmagan bo'lishi kerak).
  /// Xato bo'lsa ham logout to'xtamaydi.
  Future<void> unregister() async {
    final id = _deviceId;
    _deviceId = null;
    _registeredToken = null;
    if (id == null || id.isEmpty) return;
    try {
      await _devices.deactivate(id);
    } on ApiException catch (e) {
      debugPrint('Qurilmani o\'chirib bo\'lmadi: ${e.message}');
    }
  }

  void _onForeground(PushMessage message) {
    if (!_foreground.isClosed) _foreground.add(message);
  }

  /// Bildirishnoma bosildi — UI uni ochadi (sessiya tayyor bo'lganda).
  void openFromNotification(PushMessage message) => _onOpened(message);

  void _onOpened(PushMessage message) {
    _pendingOpen = message;
    _notify();
  }

  void _notify() {
    if (!_disposed) notifyListeners();
  }

  @override
  void dispose() {
    _disposed = true;
    _auth.removeListener(_onAuthChanged);
    for (final s in _subscriptions) {
      s.cancel();
    }
    _foreground.close();
    super.dispose();
  }
}
