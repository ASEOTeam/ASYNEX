import 'package:flutter/widgets.dart';

import '../../../core/network/api_exception.dart';
import '../data/auth_models.dart';
import '../data/auth_repository.dart';

enum AuthStatus { unknown, unauthenticated, authenticated }

/// Ilova bo'ylab sessiya holatini boshqaradi.
class AuthController extends ChangeNotifier {
  AuthController(this._repository);

  final AuthRepository _repository;

  AuthStatus _status = AuthStatus.unknown;
  AuthUser? _user;
  String? _bootstrapError;
  String? _sessionMessage;

  /// Logout'dan oldin (tokenlar hali bor paytda) chaqiriladi — masalan,
  /// push uchun qurilmani backendda o'chirish. Xatosi logout'ni to'xtatmaydi.
  Future<void> Function()? onBeforeLogout;

  AuthStatus get status => _status;
  AuthUser? get user => _user;

  /// Ishga tushishda tarmoq xatosi bo'lsa — splash ekranida "Qayta urinish".
  String? get bootstrapError => _bootstrapError;

  /// Sessiya muddati tugaganda login ekranida bir marta ko'rsatiladigan xabar.
  String? takeSessionMessage() {
    final message = _sessionMessage;
    _sessionMessage = null;
    return message;
  }

  /// Saqlangan token bo'lsa `GET /auth/me/` orqali sessiyani tiklaydi.
  Future<void> bootstrap() async {
    _bootstrapError = null;
    _status = AuthStatus.unknown;
    notifyListeners();

    if (!await _repository.hasSession()) {
      _setUnauthenticated();
      return;
    }
    try {
      _user = await _repository.me();
      _status = AuthStatus.authenticated;
      notifyListeners();
    } on ApiException catch (e) {
      if (e.statusCode == null) {
        _bootstrapError = e.message;
        notifyListeners();
      } else {
        _setUnauthenticated();
      }
    }
  }

  /// Muvaffaqiyatsiz bo'lsa [ApiException] tashlaydi (ekran xabarni ko'rsatadi).
  Future<void> login(String loginId, String password) async {
    _user = await _repository.login(loginId: loginId, password: password);
    _status = AuthStatus.authenticated;
    notifyListeners();
  }

  Future<ActivationResult> activate({
    required String loginId,
    required String activationCode,
    required String newPassword,
  }) => _repository.activate(
    loginId: loginId,
    activationCode: activationCode,
    newPassword: newPassword,
  );

  Future<void> logout() async {
    try {
      await onBeforeLogout?.call();
    } catch (_) {
      // Ikkinchi darajali amal — baribir chiqamiz.
    }
    await _repository.logout();
    _setUnauthenticated();
  }

  /// [ApiClient.onSessionExpired] dan chaqiriladi.
  void handleSessionExpired() {
    if (_status != AuthStatus.authenticated) return;
    _sessionMessage = 'Sessiya muddati tugadi. Iltimos, qayta kiring.';
    _setUnauthenticated();
  }

  void _setUnauthenticated() {
    _user = null;
    _status = AuthStatus.unauthenticated;
    notifyListeners();
  }
}

/// Widget daraxtiga [AuthController] ni uzatadi.
class AuthScope extends InheritedNotifier<AuthController> {
  const AuthScope({
    super.key,
    required AuthController controller,
    required super.child,
  }) : super(notifier: controller);

  static AuthController of(BuildContext context) =>
      context.dependOnInheritedWidgetOfExactType<AuthScope>()!.notifier!;

  /// Rebuildga obuna bo'lmasdan olish (tugma bosilganda).
  static AuthController read(BuildContext context) =>
      context.getInheritedWidgetOfExactType<AuthScope>()!.notifier!;
}
