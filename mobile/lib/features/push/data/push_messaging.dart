import '../../notifications/data/notification_target.dart';

/// Bildirishnoma ko'rsatish ruxsati holati.
enum PushPermission { granted, denied, notDetermined }

/// Kelgan push xabar (Firebase `RemoteMessage` dan mustaqil model).
class PushMessage {
  const PushMessage({this.title, this.body, this.data = const {}});

  final String? title;
  final String? body;
  final Map<String, String> data;

  /// `data.type` — hozircha backend faqat `"announcement"` yuboradi.
  String get type => data['type'] ?? '';

  /// Bosilganda ochiladigan bildirishnoma. Identifikator bo'lmasa `null`.
  NotificationTarget? get target {
    final t = NotificationTarget(
      notificationId: (data['notification_id'] ?? '').trim(),
      announcementId: (data['announcement_id'] ?? '').trim(),
    );
    return t.isEmpty ? null : t;
  }

  factory PushMessage.fromData({
    String? title,
    String? body,
    Map<String, dynamic> data = const {},
  }) => PushMessage(
    title: title,
    body: body,
    data: {
      for (final e in data.entries)
        if (e.value != null) e.key: e.value.toString(),
    },
  );
}

/// Push xizmatining abstraksiyasi. Ilovada — Firebase Cloud Messaging
/// (`FirebasePushMessaging`), testlarda — soxta (fake) implementatsiya.
abstract class PushMessaging {
  /// Backendga yuboriladigan platforma: `android` yoki `ios`.
  String get platform;

  /// Android 13+ / iOS da tizim ruxsat oynasini ko'rsatadi.
  Future<PushPermission> requestPermission();

  /// Qurilmaning FCM tokeni. Olib bo'lmasa (tarmoq, Play Services yo'q) `null`.
  Future<String?> getToken();

  /// FCM tokenni yangilaganda yangi token keladi.
  Stream<String> get onTokenRefresh;

  /// Ilova ochiq (foreground) turganda kelgan xabarlar.
  Stream<PushMessage> get onForegroundMessage;

  /// Ilova fonda turganda bildirishnoma bosildi.
  Stream<PushMessage> get onMessageOpenedApp;

  /// Ilova yopiq (terminated) turganda bildirishnoma bosilib ochilgan bo'lsa.
  Future<PushMessage?> getInitialMessage();
}
