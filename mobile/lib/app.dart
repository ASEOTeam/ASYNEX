import 'dart:async';

import 'package:flutter/material.dart';

import 'core/di/services_scope.dart';
import 'features/attendance/data/attendance_repository.dart';
import 'features/auth/application/auth_controller.dart';
import 'features/auth/presentation/login_screen.dart';
import 'features/auth/presentation/widgets/auth_widgets.dart';
import 'features/dashboard/dashboard_screen.dart';
import 'features/grades/data/grades_repository.dart';
import 'features/notifications/application/unread_count_controller.dart';
import 'features/notifications/data/notifications_repository.dart';
import 'features/notifications/presentation/notifications_screen.dart';
import 'features/push/application/push_controller.dart';
import 'features/push/data/push_messaging.dart';
import 'features/timetable/data/timetable_repository.dart';

/// Ilova ildizi: sessiya holatiga qarab Splash / Login / Dashboard ko'rsatadi.
class AsynexApp extends StatefulWidget {
  const AsynexApp({
    super.key,
    required this.controller,
    required this.timetableRepository,
    required this.attendanceRepository,
    required this.gradesRepository,
    required this.notificationsRepository,
    this.push,
  });

  final AuthController controller;
  final TimetableRepository timetableRepository;
  final AttendanceRepository attendanceRepository;
  final GradesRepository gradesRepository;
  final NotificationsRepository notificationsRepository;

  /// Push-bildirishnomalar (Firebase sozlanmagan bo'lsa `null`).
  final PushController? push;

  @override
  State<AsynexApp> createState() => _AsynexAppState();
}

class _AsynexAppState extends State<AsynexApp> with WidgetsBindingObserver {
  final _navigatorKey = GlobalKey<NavigatorState>();
  final _messengerKey = GlobalKey<ScaffoldMessengerState>();
  late final UnreadCountController _unreadCount;
  StreamSubscription<PushMessage>? _foregroundSub;
  bool _openScheduled = false;

  bool get _isAuthenticated =>
      widget.controller.status == AuthStatus.authenticated;

  @override
  void initState() {
    super.initState();
    _unreadCount = UnreadCountController(widget.notificationsRepository);
    widget.controller.addListener(_onAuthChanged);
    WidgetsBinding.instance.addObserver(this);
    final push = widget.push;
    if (push != null) {
      push.addListener(_schedulePendingOpen);
      _foregroundSub = push.foregroundMessages.listen(_onForegroundPush);
      _schedulePendingOpen();
    }
  }

  @override
  void dispose() {
    widget.controller.removeListener(_onAuthChanged);
    WidgetsBinding.instance.removeObserver(this);
    widget.push?.removeListener(_schedulePendingOpen);
    _foregroundSub?.cancel();
    _unreadCount.dispose();
    super.dispose();
  }

  /// Ilova fondan qaytganda (masalan, fonda push kelgan bo'lsa) badge
  /// soni serverdan yangilanadi.
  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.resumed && _isAuthenticated) {
      _unreadCount.refresh();
    }
  }

  /// Ilova ochiq turganda push keldi: tizim bildirishnomasi chiqmaydi,
  /// shuning uchun ilova ichida SnackBar ko'rsatamiz va badge'ni yangilaymiz.
  void _onForegroundPush(PushMessage message) {
    if (!_isAuthenticated) return;
    _unreadCount.refresh();
    final title = (message.title ?? '').trim();
    final body = (message.body ?? '').trim();
    _messengerKey.currentState
      ?..hideCurrentSnackBar()
      ..showSnackBar(
        SnackBar(
          key: const Key('push-foreground-snackbar'),
          duration: const Duration(seconds: 6),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                title.isEmpty ? 'Yangi bildirishnoma' : title,
                style: const TextStyle(fontWeight: FontWeight.bold),
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
              ),
              if (body.isNotEmpty)
                Text(body, maxLines: 2, overflow: TextOverflow.ellipsis),
            ],
          ),
          action: SnackBarAction(
            label: "Ko'rish",
            onPressed: () => widget.push?.openFromNotification(message),
          ),
        ),
      );
  }

  /// Bosilgan bildirishnomani sessiya tayyor bo'lgach ochadi (ilova yopiq
  /// bo'lsa, avval splash → sessiya tiklanadi, keyin ochiladi).
  void _schedulePendingOpen() {
    if (_openScheduled) return;
    final push = widget.push;
    if (push == null || push.pendingOpen == null || !_isAuthenticated) return;
    _openScheduled = true;
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _openScheduled = false;
      if (!mounted || !_isAuthenticated) return;
      final navigator = _navigatorKey.currentState;
      if (navigator == null) return;
      final message = push.takePendingOpen();
      if (message == null) return;
      _messengerKey.currentState?.hideCurrentSnackBar();
      navigator.popUntil((route) => route.isFirst);
      navigator.push(
        MaterialPageRoute<void>(
          builder: (_) => NotificationsScreen(openTarget: message.target),
        ),
      );
    });
    // Kadr chizilishini ta'minlaymiz (masalan, ilova endigina ochilgan bo'lsa).
    WidgetsBinding.instance.ensureVisualUpdate();
  }

  /// Sessiya tugasa (logout yoki refresh xatosi), ustidagi barcha ekranlarni
  /// (masalan Dars jadvali yoki Davomat) yopib, Login ekraniga qaytaradi.
  void _onAuthChanged() {
    if (widget.controller.status != AuthStatus.authenticated) {
      _navigatorKey.currentState?.popUntil((route) => route.isFirst);
      _messengerKey.currentState?.hideCurrentSnackBar();
      // Keyingi foydalanuvchiga eski badge soni ko'rinmasin.
      _unreadCount.reset();
    } else {
      // Yopiq ilovada bosilgan bildirishnoma sessiya tiklangach ochiladi.
      _schedulePendingOpen();
    }
  }

  @override
  Widget build(BuildContext context) {
    return AuthScope(
      controller: widget.controller,
      child: ServicesScope(
        timetable: widget.timetableRepository,
        attendance: widget.attendanceRepository,
        grades: widget.gradesRepository,
        notifications: widget.notificationsRepository,
        unreadCount: _unreadCount,
        child: MaterialApp(
          navigatorKey: _navigatorKey,
          scaffoldMessengerKey: _messengerKey,
          title: 'ASYNEX',
          debugShowCheckedModeBanner: false,
          theme: _AppTheme.build(Brightness.light),
          darkTheme: _AppTheme.build(Brightness.dark),
          home: const _AuthGate(),
        ),
      ),
    );
  }
}

class _AppTheme {
  static ThemeData build(Brightness brightness) {
    final scheme = ColorScheme.fromSeed(
      seedColor: const Color(0xFF2F5BEA),
      brightness: brightness,
    );
    return ThemeData(
      colorScheme: scheme,
      useMaterial3: true,
      inputDecorationTheme: InputDecorationTheme(
        border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
      ),
    );
  }
}

class _AuthGate extends StatelessWidget {
  const _AuthGate();

  @override
  Widget build(BuildContext context) {
    final auth = AuthScope.of(context);
    switch (auth.status) {
      case AuthStatus.unknown:
        return const _SplashScreen();
      case AuthStatus.unauthenticated:
        return const LoginScreen();
      case AuthStatus.authenticated:
        return const DashboardScreen();
    }
  }
}

class _SplashScreen extends StatelessWidget {
  const _SplashScreen();

  @override
  Widget build(BuildContext context) {
    final auth = AuthScope.of(context);
    final error = auth.bootstrapError;
    return Scaffold(
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const AsynexLogo(),
              const SizedBox(height: 32),
              if (error == null)
                const CircularProgressIndicator()
              else ...[
                Text(error, textAlign: TextAlign.center),
                const SizedBox(height: 16),
                FilledButton(
                  onPressed: auth.bootstrap,
                  child: const Text('Qayta urinish'),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}
