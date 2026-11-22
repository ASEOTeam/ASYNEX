/// Ilova sozlamalari. Qiymatlar build vaqtida `--dart-define` orqali beriladi:
///
/// ```bash
/// flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000/api/v1
/// flutter run --dart-define=USE_MOCK_API=true
/// ```
class AppConfig {
  const AppConfig({required this.apiBaseUrl, required this.useMockApi});

  /// Backend API manzili (oxirida `/` bo'lmasin), masalan `http://127.0.0.1:8000/api/v1`.
  final String apiBaseUrl;

  /// `true` bo'lsa, backend o'rniga API kontraktiga mos mock javoblar ishlatiladi.
  final bool useMockApi;

  static const String _defaultBaseUrl = 'http://127.0.0.1:8000/api/v1';

  factory AppConfig.fromEnvironment() {
    const baseUrl = String.fromEnvironment(
      'API_BASE_URL',
      defaultValue: _defaultBaseUrl,
    );
    const useMock = bool.fromEnvironment('USE_MOCK_API');
    return AppConfig(
      apiBaseUrl: baseUrl.endsWith('/')
          ? baseUrl.substring(0, baseUrl.length - 1)
          : baseUrl,
      useMockApi: useMock,
    );
  }
}
