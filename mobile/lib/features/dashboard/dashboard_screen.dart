import 'package:flutter/material.dart';

import '../attendance/presentation/attendance_screen.dart';
import '../auth/application/auth_controller.dart';
import '../grades/presentation/grades_screen.dart';
import '../timetable/presentation/timetable_screen.dart';

/// Tizimga kirgan talaba uchun vaqtinchalik bosh sahifa (placeholder).
class DashboardScreen extends StatefulWidget {
  const DashboardScreen({super.key});

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  bool _loggingOut = false;

  Future<void> _logout() async {
    setState(() => _loggingOut = true);
    await AuthScope.read(context).logout();
    // AsynexApp holat o'zgarishini ko'rib Login ekraniga o'tadi.
  }

  @override
  Widget build(BuildContext context) {
    final user = AuthScope.of(context).user;
    final theme = Theme.of(context);

    return Scaffold(
      appBar: AppBar(
        title: const Text('ASYNEX'),
        actions: [
          IconButton(
            key: const Key('logout-button'),
            tooltip: 'Chiqish',
            onPressed: _loggingOut ? null : _logout,
            icon: _loggingOut
                ? const SizedBox(
                    width: 20,
                    height: 20,
                    child: CircularProgressIndicator(strokeWidth: 2),
                  )
                : const Icon(Icons.logout),
          ),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          Text(
            'Salom, ${user?.firstName.isNotEmpty == true ? user!.firstName : user?.loginId ?? ''}!',
            key: const Key('dashboard-greeting'),
            style: theme.textTheme.headlineSmall,
          ),
          const SizedBox(height: 16),
          Card(
            child: ListTile(
              leading: const CircleAvatar(child: Icon(Icons.person)),
              title: Text(user?.fullName ?? ''),
              subtitle: Text(
                [user?.loginId, user?.email].whereType<String>().join(' · '),
              ),
            ),
          ),
          const SizedBox(height: 24),
          Card(
            child: ListTile(
              key: const Key('open-timetable'),
              leading: const Icon(Icons.calendar_today),
              title: const Text('Dars jadvali'),
              subtitle: const Text('Bugungi va boshqa kunlar darslari'),
              trailing: const Icon(Icons.chevron_right),
              onTap: () => Navigator.of(context).push(
                MaterialPageRoute<void>(
                  builder: (_) => const TimetableScreen(),
                ),
              ),
            ),
          ),
          const SizedBox(height: 8),
          Card(
            child: ListTile(
              key: const Key('open-attendance'),
              leading: const Icon(Icons.fact_check),
              title: const Text('Davomat'),
              subtitle: const Text(
                'Darslarga qatnashish tarixi va statistikasi',
              ),
              trailing: const Icon(Icons.chevron_right),
              onTap: () => Navigator.of(context).push(
                MaterialPageRoute<void>(
                  builder: (_) => const AttendanceScreen(),
                ),
              ),
            ),
          ),
          const SizedBox(height: 8),
          Card(
            child: ListTile(
              key: const Key('open-grades'),
              leading: const Icon(Icons.grade),
              title: const Text('Baholar'),
              subtitle: const Text(
                'Kurslar, oraliq va yakuniy baholar, kreditlar',
              ),
              trailing: const Icon(Icons.chevron_right),
              onTap: () => Navigator.of(context).push(
                MaterialPageRoute<void>(builder: (_) => const GradesScreen()),
              ),
            ),
          ),
          const SizedBox(height: 24),
          Text('Tez orada', style: theme.textTheme.titleMedium),
          const SizedBox(height: 8),
          for (final item in const [(Icons.campaign, "E'lonlar")])
            Card(
              child: ListTile(
                enabled: false,
                leading: Icon(item.$1),
                title: Text(item.$2),
              ),
            ),
        ],
      ),
    );
  }
}
