import '../../../core/network/api_client.dart';
import 'auth_models.dart';
import 'token_storage.dart';

/// Auth endpointlari bilan ishlovchi qatlam (docs/API_CONTRACTS.md 2.3–2.7).
class AuthRepository {
  AuthRepository({required this.api, required this.tokenStorage});

  final ApiClient api;
  final TokenStorage tokenStorage;

  /// `POST /accounts/students/activate/`
  Future<ActivationResult> activate({
    required String loginId,
    required String activationCode,
    required String newPassword,
  }) async {
    final json = await api.post(
      '/accounts/students/activate/',
      body: {
        'login_id': loginId.trim(),
        'activation_code': activationCode.trim(),
        'new_password': newPassword,
      },
    );
    return ActivationResult.fromJson(json);
  }

  /// `POST /auth/login/` — tokenlarni xavfsiz saqlaydi va foydalanuvchini qaytaradi.
  Future<AuthUser> login({
    required String loginId,
    required String password,
  }) async {
    final json = await api.post(
      '/auth/login/',
      body: {'login_id': loginId.trim(), 'password': password},
    );
    final result = LoginResult.fromJson(json);
    await tokenStorage.save(result.tokens);
    return result.user;
  }

  /// `GET /auth/me/`
  Future<AuthUser> me() async => AuthUser.fromJson(await api.get('/auth/me/'));

  Future<bool> hasSession() async => await tokenStorage.read() != null;

  /// `POST /auth/logout/` — server xato qaytarsa ham lokal sessiya tozalanadi.
  Future<void> logout() async {
    try {
      if (await hasSession()) {
        await api.post(
          '/auth/logout/',
          bodyFromTokens: (tokens) => {'refresh': tokens.refresh},
          authenticated: true,
        );
      }
    } catch (_) {
      // Refresh token allaqachon yaroqsiz yoki tarmoq yo'q — baribir chiqamiz.
    } finally {
      await tokenStorage.clear();
    }
  }
}
