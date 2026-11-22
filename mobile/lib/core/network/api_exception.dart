/// API dan qaytgan xatolikni foydalanuvchiga ko'rsatiladigan matnga aylantiradi.
class ApiException implements Exception {
  const ApiException({
    required this.message,
    this.statusCode,
    this.fieldErrors = const {},
  });

  /// Foydalanuvchiga ko'rsatiladigan asosiy xabar.
  final String message;

  /// HTTP status kodi (tarmoq xatosida `null`).
  final int? statusCode;

  /// Maydon bo'yicha xatolar, masalan `{"new_password": ["Too short"]}`.
  final Map<String, List<String>> fieldErrors;

  bool get isUnauthorized => statusCode == 401;

  factory ApiException.network() => const ApiException(
    message: "Serverga ulanib bo'lmadi. Internet aloqasini tekshirib, qayta urinib ko'ring.",
  );

  /// DRF javob tanasidan (`{"detail": ...}` yoki `{"field": [...]}`) xatolik yasaydi.
  factory ApiException.fromResponse(int statusCode, Object? body) {
    final fieldErrors = <String, List<String>>{};
    String? detail;

    if (body is Map<String, dynamic>) {
      body.forEach((key, value) {
        if (key == 'detail') {
          detail = value?.toString();
        } else if (key == 'code' || key == 'messages') {
          // simplejwt qo'shimcha maydonlari — foydalanuvchiga ko'rsatilmaydi.
        } else if (value is List) {
          fieldErrors[key] = value.map((e) => e.toString()).toList();
        } else if (value is String) {
          fieldErrors[key] = [value];
        }
      });
    }

    final message =
        detail ??
        (fieldErrors.isNotEmpty
            ? fieldErrors.values.first.first
            : _defaultMessage(statusCode));

    return ApiException(
      message: message,
      statusCode: statusCode,
      fieldErrors: fieldErrors,
    );
  }

  static String _defaultMessage(int statusCode) {
    switch (statusCode) {
      case 401:
        return 'Avtorizatsiya talab qilinadi.';
      case 403:
        return "Bu amal uchun ruxsat yo'q.";
      case 404:
        return 'Resurs topilmadi.';
      case 429:
        return "Juda ko'p urinish. Birozdan so'ng qayta urinib ko'ring.";
      default:
        if (statusCode >= 500) {
          return "Serverda xatolik yuz berdi. Keyinroq urinib ko'ring.";
        }
        return "So'rovni bajarib bo'lmadi.";
    }
  }

  @override
  String toString() => 'ApiException($statusCode): $message';
}
