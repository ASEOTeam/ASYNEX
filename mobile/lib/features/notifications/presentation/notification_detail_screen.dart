import 'package:flutter/material.dart';

import '../../timetable/presentation/uz_date_format.dart';
import '../application/notifications_controller.dart';
import '../data/notifications_models.dart';
import 'notification_widgets.dart';

/// Bitta bildirishnoma tafsilotlari. Ochilganda o'qilmagan bo'lsa,
/// avtomatik ravishda o'qilgan deb belgilanadi (badge ham yangilanadi).
class NotificationDetailScreen extends StatefulWidget {
  const NotificationDetailScreen({
    super.key,
    required this.controller,
    required this.initial,
  });

  final NotificationsController controller;
  final NotificationItem initial;

  @override
  State<NotificationDetailScreen> createState() =>
      _NotificationDetailScreenState();
}

class _NotificationDetailScreenState extends State<NotificationDetailScreen> {
  @override
  void initState() {
    super.initState();
    if (!widget.initial.isRead) {
      WidgetsBinding.instance.addPostFrameCallback((_) => _markAsRead());
    }
  }

  Future<void> _markAsRead() async {
    final ok = await widget.controller.markAsRead(widget.initial.id);
    if (ok || !mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        key: const Key('mark-read-error'),
        content: const Text("O'qilgan deb belgilab bo'lmadi."),
        action: SnackBarAction(label: 'Qayta', onPressed: _markAsRead),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: widget.controller,
      builder: (context, _) {
        final item =
            widget.controller.itemById(widget.initial.id) ?? widget.initial;
        return Scaffold(
          appBar: AppBar(title: const Text('Bildirishnoma')),
          body: _DetailBody(item: item),
        );
      },
    );
  }
}

class _DetailBody extends StatelessWidget {
  const _DetailBody({required this.item});

  final NotificationItem item;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    final muted = theme.textTheme.bodyMedium?.copyWith(
      color: scheme.onSurfaceVariant,
    );

    return ListView(
      key: const Key('notification-detail'),
      padding: const EdgeInsets.all(20),
      children: [
        if (item.isArchived) ...[
          Card(
            key: const Key('detail-archived'),
            margin: EdgeInsets.zero,
            color: scheme.surfaceContainerHighest,
            child: const ListTile(
              leading: Icon(Icons.inventory_2_outlined),
              title: Text("E'lon arxivlangan"),
              subtitle: Text("Bu e'lonning to'liq matni endi mavjud emas."),
            ),
          ),
          const SizedBox(height: 16),
        ],
        Text(
          item.title,
          key: const Key('detail-title'),
          style: theme.textTheme.headlineSmall,
        ),
        const SizedBox(height: 12),
        if (item.departmentLabel.isNotEmpty)
          _InfoRow(
            key: const Key('detail-department'),
            icon: Icons.apartment_outlined,
            text: item.departmentLabel,
            style: muted,
          ),
        if (item.createdAt != null)
          _InfoRow(
            key: const Key('detail-created'),
            icon: Icons.schedule,
            text: UzDateFormat.dateTime(item.createdAt!),
            style: muted,
          ),
        _InfoRow(
          key: const Key('detail-read-state'),
          icon: item.isRead ? Icons.done_all : Icons.markunread_outlined,
          text: item.isRead
              ? (item.readAt != null
                    ? "O'qilgan · ${UzDateFormat.dateTime(item.readAt!)}"
                    : "O'qilgan")
              : "O'qilmagan",
          style: muted,
        ),
        const Divider(height: 32),
        SelectableText(
          messagePreview(item),
          key: const Key('detail-message'),
          style: item.hasMessage
              ? theme.textTheme.bodyLarge
              : theme.textTheme.bodyLarge?.copyWith(
                  fontStyle: FontStyle.italic,
                  color: scheme.onSurfaceVariant,
                ),
        ),
      ],
    );
  }
}

class _InfoRow extends StatelessWidget {
  const _InfoRow({
    super.key,
    required this.icon,
    required this.text,
    this.style,
  });

  final IconData icon;
  final String text;
  final TextStyle? style;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 6),
      child: Row(
        children: [
          Icon(icon, size: 18, color: style?.color),
          const SizedBox(width: 8),
          Expanded(child: Text(text, style: style)),
        ],
      ),
    );
  }
}
