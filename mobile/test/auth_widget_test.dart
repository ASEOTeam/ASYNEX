import 'package:asynex_mobile/app.dart';
import 'package:asynex_mobile/features/auth/application/auth_controller.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'helpers.dart';

Future<TestStack> pumpApp(WidgetTester tester) async {
  final s = TestStack(latency: const Duration(milliseconds: 50));
  await tester.pumpWidget(
    AsynexApp(
      controller: s.controller,
      timetableRepository: s.timetable,
      attendanceRepository: s.attendance,
      gradesRepository: s.grades,
      notificationsRepository: s.notifications,
    ),
  );
  s.controller.bootstrap();
  await tester.pumpAndSettle();
  return s;
}

void main() {
  testWidgets('shows validation errors for empty login form', (tester) async {
    await pumpApp(tester);

    await tester.tap(find.byKey(const Key('login-button')));
    await tester.pump();

    expect(find.text('Login ID kiriting'), findsOneWidget);
    expect(find.text('Parol kiriting'), findsOneWidget);
  });

  testWidgets('wrong password shows error banner', (tester) async {
    await pumpApp(tester);

    await tester.enterText(
      find.byKey(const Key('login-id-field')),
      validLoginId,
    );
    await tester.enterText(
      find.descendant(
        of: find.byKey(const Key('password-field')),
        matching: find.byType(TextFormField),
      ),
      'wrong-password',
    );
    await tester.tap(find.byKey(const Key('login-button')));
    await tester.pump();
    expect(find.byType(CircularProgressIndicator), findsOneWidget); // loading

    await tester.pumpAndSettle();
    expect(find.byKey(const Key('error-banner')), findsOneWidget);
    expect(find.text("Login ID yoki parol noto'g'ri."), findsOneWidget);
  });

  testWidgets('successful login opens dashboard, logout returns to login', (
    tester,
  ) async {
    final s = await pumpApp(tester);

    await tester.enterText(
      find.byKey(const Key('login-id-field')),
      validLoginId,
    );
    await tester.enterText(
      find.descendant(
        of: find.byKey(const Key('password-field')),
        matching: find.byType(TextFormField),
      ),
      validPassword,
    );
    await tester.tap(find.byKey(const Key('login-button')));
    await tester.pumpAndSettle();

    expect(s.controller.status, AuthStatus.authenticated);
    expect(find.text('Salom, Javohir!'), findsOneWidget);

    await tester.tap(find.byKey(const Key('logout-button')));
    await tester.pumpAndSettle();

    expect(s.controller.status, AuthStatus.unauthenticated);
    expect(find.byKey(const Key('login-button')), findsOneWidget);
    expect(await s.storage.read(), isNull);
  });

  testWidgets('activation flow returns to login with prefilled login ID', (
    tester,
  ) async {
    await pumpApp(tester);

    await tester.tap(find.byKey(const Key('open-activation-button')));
    await tester.pumpAndSettle();

    Finder inner(String key) => find.descendant(
      of: find.byKey(Key(key)),
      matching: find.byType(TextFormField),
    );

    await tester.enterText(
      find.byKey(const Key('activation-login-id-field')),
      pendingLoginId,
    );
    await tester.enterText(
      find.byKey(const Key('activation-code-field')),
      'WRONGCODE',
    );
    await tester.enterText(
      inner('activation-password-field'),
      'NewStrongPass!1',
    );
    await tester.enterText(
      inner('activation-confirm-field'),
      'NewStrongPass!1',
    );
    await tester.ensureVisible(find.byKey(const Key('activate-button')));
    await tester.tap(find.byKey(const Key('activate-button')));
    await tester.pumpAndSettle();

    expect(
      find.text("Login ID yoki aktivatsiya kodi noto'g'ri."),
      findsOneWidget,
    );

    await tester.enterText(
      find.byKey(const Key('activation-code-field')),
      activationCode,
    );
    await tester.ensureVisible(find.byKey(const Key('activate-button')));
    await tester.tap(find.byKey(const Key('activate-button')));
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('login-button')), findsOneWidget);
    expect(find.text(pendingLoginId), findsOneWidget);
    expect(
      find.text('Akkaunt faollashtirildi. Endi yangi parol bilan kiring.'),
      findsOneWidget,
    );
  });

  testWidgets('activation validates password confirmation', (tester) async {
    await pumpApp(tester);
    await tester.tap(find.byKey(const Key('open-activation-button')));
    await tester.pumpAndSettle();

    Finder inner(String key) => find.descendant(
      of: find.byKey(Key(key)),
      matching: find.byType(TextFormField),
    );
    await tester.enterText(
      inner('activation-password-field'),
      'NewStrongPass!1',
    );
    await tester.enterText(inner('activation-confirm-field'), 'Different!1');
    await tester.ensureVisible(find.byKey(const Key('activate-button')));
    await tester.tap(find.byKey(const Key('activate-button')));
    await tester.pump();

    expect(find.text('Parollar mos kelmadi'), findsOneWidget);
  });
}
