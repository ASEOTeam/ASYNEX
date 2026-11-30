// Haqiqiy (lokal) Django backendga qarshi end-to-end tekshiruv.
// Odatda o'tkazib yuboriladi; ishga tushirish uchun:
//
//   flutter test test/live_backend_test.dart \
//     --dart-define=LIVE_API_BASE_URL=http://127.0.0.1:8000/api/v1 \
//     --dart-define=LIVE_LOGIN_ID=STU2026777 \
//     --dart-define=LIVE_ACTIVATION_CODE=<provision dan olingan kod>
//
// Dars jadvalini (lokal yoki Render staging) tekshirish:
//
//   flutter test test/live_backend_test.dart \
//     --dart-define=LIVE_API_BASE_URL=https://asynex-backend-staging.onrender.com/api/v1 \
//     --dart-define=LIVE_LOGIN_ID=<talaba login_id> \
//     --dart-define=LIVE_PASSWORD=<parol> \
//     --dart-define=LIVE_TIMETABLE_DATE=2026-11-23   # ixtiyoriy, standart: bugun
//
// Login/parollar faqat buyruq qatorida beriladi — kodga yozilmaydi.
import 'dart:io';

import 'package:asynex_mobile/core/network/api_client.dart';
import 'package:asynex_mobile/core/network/api_exception.dart';
import 'package:asynex_mobile/features/auth/data/auth_repository.dart';
import 'package:asynex_mobile/features/auth/data/token_storage.dart';
import 'package:asynex_mobile/features/timetable/data/timetable_repository.dart';
import 'package:flutter_test/flutter_test.dart';

const _baseUrl = String.fromEnvironment('LIVE_API_BASE_URL');
const _loginId = String.fromEnvironment('LIVE_LOGIN_ID');
const _code = String.fromEnvironment('LIVE_ACTIVATION_CODE');
const _password = String.fromEnvironment('LIVE_PASSWORD');
const _timetableDate = String.fromEnvironment('LIVE_TIMETABLE_DATE');

void main() {
  final skip = _baseUrl.isEmpty || _loginId.isEmpty || _code.isEmpty
      ? 'LIVE_API_BASE_URL / LIVE_LOGIN_ID / LIVE_ACTIVATION_CODE berilmagan'
      : false;

  test('activate → login → me → refresh → logout (live)', () async {
    HttpOverrides.global = null; // flutter_test tarmoqni bloklaydi — ochamiz.
    final storage = InMemoryTokenStorage();
    final api = ApiClient(baseUrl: _baseUrl, tokenStorage: storage);
    final repo = AuthRepository(api: api, tokenStorage: storage);
    const password = 'LiveTestPass!2026';

    final activation = await repo.activate(
      loginId: _loginId,
      activationCode: _code,
      newPassword: password,
    );
    expect(activation.status, 'activated');

    final user = await repo.login(loginId: _loginId, password: password);
    expect(user.loginId, _loginId);
    expect(user.isStudent, isTrue);

    expect((await repo.me()).loginId, _loginId);

    // Access tokenni buzamiz → ApiClient refresh qilib, so'rovni qaytaradi.
    final tokens = (await storage.read())!;
    await storage.save(
      tokens.copyWith(access: '${tokens.access.substring(0, 20)}broken'),
    );
    expect((await repo.me()).loginId, _loginId);
    expect((await storage.read())!.refresh, isNot(tokens.refresh));

    await repo.logout();
    expect(await storage.read(), isNull);

    // Eski refresh token qora ro'yxatda bo'lishi kerak.
    await expectLater(
      api.post('/auth/refresh/', body: {'refresh': tokens.refresh}),
      throwsA(isA<ApiException>()),
    );
  }, skip: skip);

  test(
    'login → timetable (live)',
    () async {
      HttpOverrides.global = null;
      final storage = InMemoryTokenStorage();
      final api = ApiClient(baseUrl: _baseUrl, tokenStorage: storage);
      final auth = AuthRepository(api: api, tokenStorage: storage);
      final timetable = TimetableRepository(api);

      await auth.login(loginId: _loginId, password: _password);
      final date = _timetableDate.isEmpty
          ? DateTime.now()
          : DateTime.parse(_timetableDate);

      final day = await timetable.fetchDay(date);
      expect(day.date, DateTime(date.year, date.month, date.day));
      expect(day.weekday, date.weekday);
      // ignore: avoid_print
      print(
        'Timetable ${TimetableRepository.formatApiDate(date)}: '
        '${day.lessons.length} lesson(s) '
        '${day.lessons.map((l) => '${l.startLabel} ${l.subject.code} '
            '${l.room.code} ${l.academicGroupCodes}').toList()}',
      );

      // Access token buzilganda ham refresh orqali ishlaydi.
      final tokens = (await storage.read())!;
      await storage.save(tokens.copyWith(access: 'broken'));
      expect(
        (await timetable.fetchDay(date)).lessons.length,
        day.lessons.length,
      );

      await auth.logout();
    },
    skip: _baseUrl.isEmpty || _loginId.isEmpty || _password.isEmpty
        ? 'LIVE_API_BASE_URL / LIVE_LOGIN_ID / LIVE_PASSWORD berilmagan'
        : false,
  );
}
