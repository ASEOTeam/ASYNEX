import '../../../core/network/api_client.dart';

/// `POST /me/devices/` javobi (backend `DeviceResponseSerializer`).
/// Backend `fcm_token` ni hech qachon qaytarmaydi.
class RegisteredDevice {
  const RegisteredDevice({
    required this.id,
    required this.platform,
    required this.isActive,
  });

  final String id;
  final String platform;
  final bool isActive;

  factory RegisteredDevice.fromJson(Map<String, dynamic> json) =>
      RegisteredDevice(
        id: (json['id'] ?? '').toString(),
        platform: (json['platform'] ?? '').toString(),
        isActive: json['is_active'] != false,
      );
}

/// Qurilmaning FCM tokenini backendda ro'yxatdan o'tkazish
/// (backend/apps/notifications/me_urls.py).
class DeviceRepository {
  DeviceRepository(this.api);

  final ApiClient api;

  /// `POST /me/devices/` — `{"fcm_token": "...", "platform": "android"}`.
  /// Backend token bo'yicha upsert qiladi: shu token bor bo'lsa `200`
  /// (qayta faollashtiradi va joriy foydalanuvchiga biriktiradi), yo'q
  /// bo'lsa `201`. Shuning uchun takroriy yozuvlar paydo bo'lmaydi.
  Future<RegisteredDevice> register({
    required String fcmToken,
    required String platform,
  }) async {
    final json = await api.post(
      '/me/devices/',
      body: {'fcm_token': fcmToken, 'platform': platform},
      authenticated: true,
    );
    return RegisteredDevice.fromJson(json);
  }

  /// `DELETE /me/devices/{id}/` — qurilmani o'chiradi (`is_active=false`),
  /// shundan keyin unga push yuborilmaydi. Javob: `204`.
  Future<void> deactivate(String deviceId) async {
    await api.delete('/me/devices/$deviceId/');
  }
}
