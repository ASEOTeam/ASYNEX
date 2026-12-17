import 'package:flutter/material.dart';

import '../../core/di/services_scope.dart';
import '../../core/theme/app_theme.dart';
import '../attendance/presentation/attendance_screen.dart';
import '../auth/application/auth_controller.dart';
import '../grades/presentation/grades_screen.dart';
import '../notifications/presentation/notification_widgets.dart';
import '../notifications/presentation/notifications_screen.dart';
import '../timetable/presentation/timetable_screen.dart';

/// Tizimga kirgan talaba uchun vaqtinchalik bosh sahifa (placeholder).
class DashboardScreen extends StatefulWidget {
  const DashboardScreen({super.key});

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  bool _loggingOut = false;

  @override
  void initState() {
    super.initState();
    // Bosh sahifa ochilganda o'qilmagan bildirishnomalar soni olinadi.
    ServicesScope.of(context).unreadCount.refresh();
  }

  void _openNotifications() {
    Navigator.of(context).push(
      MaterialPageRoute<void>(builder: (_) => const NotificationsScreen()),
    );
  }

  Future<void> _logout() async {
    setState(() => _loggingOut = true);
    await AuthScope.read(context).logout();
    // AsynexApp holat o'zgarishini ko'rib Login ekraniga o'tadi.
  }

  @override
  Widget build(BuildContext context) {
    final user = AuthScope.of(context).user;
    final theme = Theme.of(context);
    final unreadCount = ServicesScope.of(context).unreadCount;

    return Scaffold(
      appBar: AppBar(
        title: const Text('ASYNEX'),
        actions: [
          ListenableBuilder(
            listenable: unreadCount,
            builder: (context, _) => IconButton(
              key: const Key('notifications-button'),
              tooltip: 'Bildirishnomalar',
              onPressed: _openNotifications,
              icon: UnreadBadge(
                count: unreadCount.count,
                child: const Icon(Icons.notifications_outlined),
              ),
            ),
          ),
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
        padding: const EdgeInsets.fromLTRB(16, 8, 16, 24),
        children: [
          _ProfileHeader(
            greeting:
                'Salom, ${user?.firstName.isNotEmpty == true ? user!.firstName : user?.loginId ?? ''}!',
            fullName: user?.fullName ?? '',
            details: [
              user?.loginId,
              user?.email,
            ].whereType<String>().join(' · '),
          ),
          const SizedBox(height: 24),
          _SectionLabel("Bo'limlar", theme: theme),
          const SizedBox(height: 10),
          _FeatureTile(
            tileKey: const Key('open-timetable'),
            icon: Icons.calendar_month_rounded,
            color: const Color(0xFF2F5BEA),
            title: 'Dars jadvali',
            subtitle: 'Bugungi va boshqa kunlar darslari',
            onTap: () => Navigator.of(context).push(
              MaterialPageRoute<void>(builder: (_) => const TimetableScreen()),
            ),
          ),
          const SizedBox(height: 10),
          _FeatureTile(
            tileKey: const Key('open-attendance'),
            icon: Icons.fact_check_rounded,
            color: const Color(0xFF16A34A),
            title: 'Davomat',
            subtitle: 'Darslarga qatnashish tarixi va statistikasi',
            onTap: () => Navigator.of(context).push(
              MaterialPageRoute<void>(builder: (_) => const AttendanceScreen()),
            ),
          ),
          const SizedBox(height: 10),
          _FeatureTile(
            tileKey: const Key('open-grades'),
            icon: Icons.workspace_premium_rounded,
            color: const Color(0xFFF59E0B),
            title: 'Baholar',
            subtitle: 'Kurslar, oraliq va yakuniy baholar, kreditlar',
            onTap: () => Navigator.of(context).push(
              MaterialPageRoute<void>(builder: (_) => const GradesScreen()),
            ),
          ),
          const SizedBox(height: 10),
          ListenableBuilder(
            listenable: unreadCount,
            builder: (context, _) {
              final count = unreadCount.count ?? 0;
              return _FeatureTile(
                tileKey: const Key('open-notifications'),
                icon: Icons.notifications_rounded,
                color: const Color(0xFF8B5CF6),
                title: 'Bildirishnomalar',
                subtitle: count > 0
                    ? "$count ta o'qilmagan bildirishnoma"
                    : "E'lonlar va xabarlar",
                badge: count > 0
                    ? Badge(
                        key: const Key('dashboard-unread-count'),
                        label: Text(count > 99 ? '99+' : '$count'),
                      )
                    : null,
                onTap: _openNotifications,
              );
            },
          ),
          const SizedBox(height: 28),
          _SectionLabel('Tez orada', theme: theme),
          const SizedBox(height: 10),
          for (final item in const [(Icons.campaign_rounded, "E'lonlar")])
            _FeatureTile(
              icon: item.$1,
              color: theme.colorScheme.outline,
              title: item.$2,
              enabled: false,
            ),
        ],
      ),
    );
  }
}

/// Bosh sahifa tepasidagi gradientli profil kartasi.
class _ProfileHeader extends StatelessWidget {
  const _ProfileHeader({
    required this.greeting,
    required this.fullName,
    required this.details,
  });

  final String greeting;
  final String fullName;
  final String details;

  String get _initials {
    final parts = fullName.trim().split(RegExp(r'\s+'))
      ..removeWhere((p) => p.isEmpty);
    if (parts.isEmpty) return '?';
    return parts.take(2).map((p) => p[0].toUpperCase()).join();
  }

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        gradient: AppTheme.brandGradient,
        borderRadius: BorderRadius.circular(24),
        boxShadow: [
          BoxShadow(
            color: AppTheme.brand.withValues(alpha: 0.28),
            blurRadius: 24,
            offset: const Offset(0, 10),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            greeting,
            key: const Key('dashboard-greeting'),
            style: text.headlineSmall?.copyWith(color: Colors.white),
          ),
          const SizedBox(height: 4),
          Text(
            'Bugun ham samarali kun bo\'lsin',
            style: text.bodyMedium?.copyWith(
              color: Colors.white.withValues(alpha: 0.85),
            ),
          ),
          const SizedBox(height: 20),
          Container(
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: Colors.white.withValues(alpha: 0.14),
              borderRadius: BorderRadius.circular(16),
              border: Border.all(color: Colors.white.withValues(alpha: 0.18)),
            ),
            child: Row(
              children: [
                CircleAvatar(
                  radius: 22,
                  backgroundColor: Colors.white,
                  foregroundColor: AppTheme.brand,
                  child: Text(
                    _initials,
                    style: const TextStyle(fontWeight: FontWeight.w700),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        fullName,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: text.titleMedium?.copyWith(color: Colors.white),
                      ),
                      if (details.isNotEmpty)
                        Text(
                          details,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: text.bodySmall?.copyWith(
                            color: Colors.white.withValues(alpha: 0.8),
                          ),
                        ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _SectionLabel extends StatelessWidget {
  const _SectionLabel(this.label, {required this.theme});

  final String label;
  final ThemeData theme;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(left: 4),
      child: Text(
        label,
        style: theme.textTheme.titleMedium?.copyWith(
          color: theme.colorScheme.onSurfaceVariant,
        ),
      ),
    );
  }
}

/// Rangli ikonkali bo'lim kartasi.
class _FeatureTile extends StatelessWidget {
  const _FeatureTile({
    this.tileKey,
    required this.icon,
    required this.color,
    required this.title,
    this.subtitle,
    this.badge,
    this.onTap,
    this.enabled = true,
  });

  final Key? tileKey;
  final IconData icon;
  final Color color;
  final String title;
  final String? subtitle;
  final Widget? badge;
  final VoidCallback? onTap;
  final bool enabled;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Card(
      child: ListTile(
        key: tileKey,
        enabled: enabled,
        minVerticalPadding: 14,
        leading: Container(
          width: 46,
          height: 46,
          decoration: BoxDecoration(
            color: color.withValues(alpha: enabled ? 0.12 : 0.08),
            borderRadius: BorderRadius.circular(14),
          ),
          alignment: Alignment.center,
          child: Icon(icon, color: color),
        ),
        title: Text(title, style: theme.textTheme.titleMedium),
        subtitle: subtitle == null ? null : Text(subtitle!),
        trailing: enabled
            ? Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  if (badge != null) ...[badge!, const SizedBox(width: 6)],
                  Icon(
                    Icons.chevron_right_rounded,
                    color: theme.colorScheme.onSurfaceVariant,
                  ),
                ],
              )
            : null,
        onTap: onTap,
      ),
    );
  }
}
