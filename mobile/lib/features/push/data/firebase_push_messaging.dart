import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_messaging/firebase_messaging.dart';
import 'package:flutter/foundation.dart';

import 'push_messaging.dart';

/// Ilova fonda yoki yopiq turganda kelgan xabarlar uchun handler.
///
/// `notification` bo'limi bor xabarlarni (backend aynan shunday yuboradi)
/// Android tizimi o'zi ko'rsatadi; bu yerda faqat Firebase ishga tushiriladi.
/// O'qilmaganlar soni ilova qayta ochilganda serverdan yangilanadi.
@pragma('vm:entry-point')
Future<void> firebaseMessagingBackgroundHandler(RemoteMessage message) async {
  await Firebase.initializeApp();
}

/// Firebase'ni ishga tushiradi va push xizmatini qaytaradi.
///
/// Hozircha faqat Android sozlangan (`android/app/google-services.json`).
/// Konfiguratsiya yo'q yoki xato bo'lsa `null` qaytadi — ilova push'siz
/// ishlashda davom etadi (login, inbox va boshqa ekranlar ta'sirlanmaydi).
Future<PushMessaging?> initializeFirebasePush({
  TargetPlatform? platform,
  Future<void> Function()? initializeApp,
  PushMessaging Function()? createMessaging,
}) async {
  final target = platform ?? defaultTargetPlatform;
  if (kIsWeb || target != TargetPlatform.android) return null;
  try {
    await (initializeApp ?? _initializeFirebase)();
    return (createMessaging ?? FirebasePushMessaging.new)();
  } catch (e) {
    debugPrint('Firebase ishga tushmadi, push-bildirishnomalar o\'chiq: $e');
    return null;
  }
}

Future<void> _initializeFirebase() async {
  await Firebase.initializeApp();
  FirebaseMessaging.onBackgroundMessage(firebaseMessagingBackgroundHandler);
}

/// Firebase Cloud Messaging asosidagi [PushMessaging].
class FirebasePushMessaging implements PushMessaging {
  FirebasePushMessaging() : _messaging = FirebaseMessaging.instance;

  final FirebaseMessaging _messaging;

  @override
  String get platform =>
      defaultTargetPlatform == TargetPlatform.iOS ? 'ios' : 'android';

  @override
  Future<PushPermission> requestPermission() async {
    try {
      final settings = await _messaging.requestPermission();
      switch (settings.authorizationStatus) {
        case AuthorizationStatus.authorized:
        case AuthorizationStatus.provisional:
          return PushPermission.granted;
        case AuthorizationStatus.denied:
        case AuthorizationStatus.deniedPermanently:
          return PushPermission.denied;
        case AuthorizationStatus.notDetermined:
          return PushPermission.notDetermined;
      }
    } catch (e) {
      debugPrint('Bildirishnoma ruxsatini so\'rab bo\'lmadi: $e');
      return PushPermission.notDetermined;
    }
  }

  // Eslatma: firebase_messaging 17 da `getToken`/`onTokenRefresh` o'rniga
  // FID (`register`/`onRegistered`) tavsiya qilinadi. Lekin backend
  // (apps/notifications/fcm.py) Firebase Admin `send_each_for_multicast`
  // orqali aynan FCM *registration token* larga yuboradi — FID u bilan
  // ishlamaydi. Shuning uchun backend FID'ga o'tmaguncha token API qoladi.
  @override
  Future<String?> getToken() async {
    try {
      // ignore: deprecated_member_use
      return await _messaging.getToken();
    } catch (e) {
      // Token qiymati hech qachon logga yozilmaydi.
      debugPrint('FCM tokenni olib bo\'lmadi: ${e.runtimeType}');
      return null;
    }
  }

  @override
  // ignore: deprecated_member_use
  Stream<String> get onTokenRefresh => _messaging.onTokenRefresh;

  @override
  Stream<PushMessage> get onForegroundMessage =>
      FirebaseMessaging.onMessage.map(_convert);

  @override
  Stream<PushMessage> get onMessageOpenedApp =>
      FirebaseMessaging.onMessageOpenedApp.map(_convert);

  @override
  Future<PushMessage?> getInitialMessage() async {
    final message = await _messaging.getInitialMessage();
    return message == null ? null : _convert(message);
  }

  static PushMessage _convert(RemoteMessage m) => PushMessage.fromData(
    title: m.notification?.title,
    body: m.notification?.body,
    data: m.data,
  );
}
