import 'dart:async';
import 'dart:convert';

import 'package:http/http.dart' as http;

import '../../features/auth/data/auth_models.dart';
import '../../features/auth/data/token_storage.dart';
import 'api_exception.dart';

/// Barcha HTTP so'rovlar uchun yagona mijoz.
///
/// - `authenticated: true` bo'lgan so'rovlarga `Authorization: Bearer <access>` qo'shadi.
/// - Server `401` qaytarsa, `refresh` token bilan bir marta yangi token oladi va
///   so'rovni qayta yuboradi (bir vaqtdagi bir nechta 401 uchun bitta refresh).
/// - Refresh ham muvaffaqiyatsiz bo'lsa, tokenlarni o'chiradi va
///   [onSessionExpired] ni chaqiradi.
class ApiClient {
  ApiClient({
    required this.baseUrl,
    required this.tokenStorage,
    http.Client? httpClient,
    this.timeout = const Duration(seconds: 20),
  }) : _http = httpClient ?? http.Client();

  final String baseUrl;
  final TokenStorage tokenStorage;
  final Duration timeout;
  final http.Client _http;

  /// Sessiya tugaganda (refresh token yaroqsiz) chaqiriladi.
  void Function()? onSessionExpired;

  Future<AuthTokens?>? _refreshInFlight;

  static const refreshPath = '/auth/refresh/';

  Future<Map<String, dynamic>> get(String path, {bool authenticated = true}) =>
      _send('GET', path, authenticated: authenticated);

  Future<Map<String, dynamic>> patch(
    String path, {
    Map<String, dynamic>? body,
    bool authenticated = true,
  }) => _send('PATCH', path, body: body, authenticated: authenticated);

  /// `204 No Content` javobida bo'sh `Map` qaytaradi.
  Future<Map<String, dynamic>> delete(
    String path, {
    bool authenticated = true,
  }) => _send('DELETE', path, authenticated: authenticated);

  /// [bodyFromTokens] — tanani joriy tokenlardan yasash uchun (masalan logout).
  /// Refreshdan keyin qayta yuborilganda yangi tokenlar bilan qayta hisoblanadi.
  Future<Map<String, dynamic>> post(
    String path, {
    Map<String, dynamic>? body,
    Map<String, dynamic> Function(AuthTokens tokens)? bodyFromTokens,
    bool authenticated = false,
  }) => _send(
    'POST',
    path,
    body: body,
    bodyFromTokens: bodyFromTokens,
    authenticated: authenticated,
  );

  Future<Map<String, dynamic>> _send(
    String method,
    String path, {
    Map<String, dynamic>? body,
    Map<String, dynamic> Function(AuthTokens tokens)? bodyFromTokens,
    required bool authenticated,
  }) async {
    var tokens = authenticated ? await tokenStorage.read() : null;
    if (authenticated && tokens == null) {
      _expireSession();
      throw ApiException.fromResponse(401, null);
    }

    Map<String, dynamic>? bodyFor(AuthTokens? t) =>
        (bodyFromTokens != null && t != null) ? bodyFromTokens(t) : body;

    var response = await _rawRequest(
      method,
      path,
      bodyFor(tokens),
      tokens?.access,
    );

    if (authenticated && response.statusCode == 401) {
      tokens = await _refreshTokens(tokens!);
      if (tokens == null) {
        throw ApiException.fromResponse(401, _decode(response));
      }
      response = await _rawRequest(
        method,
        path,
        bodyFor(tokens),
        tokens.access,
      );
      if (response.statusCode == 401) {
        await tokenStorage.clear();
        _expireSession();
      }
    }

    final decoded = _decode(response);
    if (response.statusCode >= 200 && response.statusCode < 300) {
      return decoded is Map<String, dynamic> ? decoded : <String, dynamic>{};
    }
    throw ApiException.fromResponse(response.statusCode, decoded);
  }

  /// Bir vaqtda kelgan bir nechta 401 uchun faqat bitta refresh so'rovi yuboriladi.
  Future<AuthTokens?> _refreshTokens(AuthTokens current) {
    return _refreshInFlight ??= _doRefresh(current).whenComplete(() {
      _refreshInFlight = null;
    });
  }

  Future<AuthTokens?> _doRefresh(AuthTokens current) async {
    // Boshqa so'rov tokenni allaqachon yangilagan bo'lishi mumkin.
    final stored = await tokenStorage.read();
    if (stored != null && stored.access != current.access) return stored;

    // Tarmoq xatosida ApiException yuqoriga chiqadi va sessiya saqlanib qoladi.
    final response = await _rawRequest('POST', refreshPath, {
      'refresh': current.refresh,
    }, null);
    if (response.statusCode == 200) {
      final fresh = AuthTokens.fromJson(
        _decode(response) as Map<String, dynamic>,
      );
      await tokenStorage.save(fresh);
      return fresh;
    }

    await tokenStorage.clear();
    _expireSession();
    return null;
  }

  void _expireSession() => onSessionExpired?.call();

  Future<http.Response> _rawRequest(
    String method,
    String path,
    Map<String, dynamic>? body,
    String? accessToken,
  ) async {
    final request = http.Request(method, Uri.parse('$baseUrl$path'))
      ..headers['Accept'] = 'application/json';
    if (body != null) {
      request.headers['Content-Type'] = 'application/json';
      request.body = jsonEncode(body);
    }
    if (accessToken != null) {
      request.headers['Authorization'] = 'Bearer $accessToken';
    }

    try {
      final streamed = await _http.send(request).timeout(timeout);
      return await http.Response.fromStream(streamed);
    } on TimeoutException {
      throw ApiException.network();
    } on http.ClientException {
      throw ApiException.network();
    }
  }

  Object? _decode(http.Response response) {
    if (response.body.isEmpty) return null;
    try {
      return jsonDecode(utf8.decode(response.bodyBytes));
    } on FormatException {
      return null;
    }
  }

  void close() => _http.close();
}
