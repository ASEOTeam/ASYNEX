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
  });

  final AuthController controller;
  final TimetableRepository timetableRepository;
  final AttendanceRepository attendanceRepository;
  final GradesRepository gradesRepository;
  final NotificationsRepository notificationsRepository;

  @override
  State<AsynexApp> createState() => _AsynexAppState();
}

class _AsynexAppState extends State<AsynexApp> {
  final _navigatorKey = GlobalKey<NavigatorState>();
  late final UnreadCountController _unreadCount;

  @override
  void initState() {
    super.initState();
    _unreadCount = UnreadCountController(widget.notificationsRepository);
    widget.controller.addListener(_onAuthChanged);
  }

  @override
  void dispose() {
    widget.controller.removeListener(_onAuthChanged);
    _unreadCount.dispose();
    super.dispose();
  }

  /// Sessiya tugasa (logout yoki refresh xatosi), ustidagi barcha ekranlarni
  /// (masalan Dars jadvali yoki Davomat) yopib, Login ekraniga qaytaradi.
  void _onAuthChanged() {
    if (widget.controller.status != AuthStatus.authenticated) {
      _navigatorKey.currentState?.popUntil((route) => route.isFirst);
      // Keyingi foydalanuvchiga eski badge soni ko'rinmasin.
      _unreadCount.reset();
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
