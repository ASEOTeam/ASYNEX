import 'package:flutter/material.dart';

import '../../timetable/presentation/uz_date_format.dart';
import '../data/notifications_models.dart';

/// O'qilmagan bildirishnomalar soni uchun badge (0 yoki `null` bo'lsa ko'rinmaydi).
class UnreadBadge extends StatelessWidget {
  const UnreadBadge({super.key, required this.count, required this.child});

  final int? count;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    final value = count ?? 0;
    return Badge(
      key: const Key('unread-badge'),
      isLabelVisible: value > 0,
      label: Text(
        value > 99 ? '99+' : '$value',
        key: const Key('unread-badge-label'),
      ),
      child: child,
    );
  }
}

/// Ro'yxatdagi bitta bildirishnoma. O'qilmaganlari rangli fon, qalin sarlavha
/// va nuqta bilan ajralib turadi.
class NotificationTile extends StatelessWidget {
  const NotificationTile({super.key, required this.item, this.onTap});

  final NotificationItem item;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    final unread = !item.isRead;
    final muted = theme.textTheme.bodySmall?.copyWith(
      color: scheme.onSurfaceVariant,
    );

    return Card(
      key: Key('notification-${item.id}'),
      margin: EdgeInsets.zero,
      elevation: 0,
      color: unread
          ? scheme.primaryContainer.withValues(alpha: 0.55)
          : scheme.surfaceContainerLow,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
        side: BorderSide(
          color: unread
              ? scheme.primary.withValues(alpha: 0.4)
              : scheme.outlineVariant,
        ),
      ),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsets.fromLTRB(12, 12, 16, 12),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Icon(
                item.isArchived
                    ? Icons.inventory_2_outlined
                    : (unread
                          ? Icons.notifications_active
                          : Icons.notifications_none),
                color: unread ? scheme.primary : scheme.onSurfaceVariant,
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Expanded(
                          child: Text(
                            item.title,
                            maxLines: 2,
                            overflow: TextOverflow.ellipsis,
                            style: theme.textTheme.titleSmall?.copyWith(
                              fontWeight: unread
                                  ? FontWeight.w700
                                  : FontWeight.w500,
                            ),
                          ),
                        ),
                        if (unread)
                          Container(
                            key: Key('unread-dot-${item.id}'),
                            margin: const EdgeInsets.only(left: 8),
                            width: 10,
                            height: 10,
                            decoration: BoxDecoration(
                              color: scheme.primary,
                              shape: BoxShape.circle,
                            ),
                          ),
                      ],
                    ),
                    const SizedBox(height: 4),
                    Text(
                      messagePreview(item),
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                      style: item.hasMessage
                          ? theme.textTheme.bodyMedium
                          : theme.textTheme.bodyMedium?.copyWith(
                              fontStyle: FontStyle.italic,
                              color: scheme.onSurfaceVariant,
                            ),
                    ),
                    const SizedBox(height: 8),
                    Wrap(
                      spacing: 12,
                      runSpacing: 4,
                      crossAxisAlignment: WrapCrossAlignment.center,
                      children: [
                        if (item.departmentLabel.isNotEmpty)
                          _Meta(
                            icon: Icons.apartment_outlined,
                            text: item.departmentLabel,
                            style: muted,
                          ),
                        if (item.createdAt != null)
                          _Meta(
                            icon: Icons.schedule,
                            text: UzDateFormat.dateTime(item.createdAt!),
                            style: muted,
                          ),
                        if (item.isArchived)
                          _Meta(
                            key: Key('archived-${item.id}'),
                            icon: Icons.archive_outlined,
                            text: 'Arxivlangan',
                            style: muted,
                          ),
                      ],
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

/// Ro'yxat va tafsilot ekranida bo'sh xabar o'rniga ko'rsatiladigan matn.
String messagePreview(NotificationItem item) {
  if (item.hasMessage) return item.message;
  if (item.isArchived) {
    return "Bu e'lon arxivlangan, uning matni endi mavjud emas.";
  }
  return "Xabar matni yo'q.";
}

class _Meta extends StatelessWidget {
  const _Meta({super.key, required this.icon, required this.text, this.style});

  final IconData icon;
  final String text;
  final TextStyle? style;

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon, size: 14, color: style?.color),
        const SizedBox(width: 4),
        Flexible(child: Text(text, style: style)),
      ],
    );
  }
}
