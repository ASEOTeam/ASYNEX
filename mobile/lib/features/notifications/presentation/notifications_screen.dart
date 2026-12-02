import 'package:flutter/material.dart';

import '../../../core/di/services_scope.dart';
import '../../../core/widgets/state_views.dart';
import '../application/notifications_controller.dart';
import '../data/notification_target.dart';
import 'notification_detail_screen.dart';
import 'notification_widgets.dart';

/// Talabaning bildirishnomalar qutisi: ro'yxat, o'qilmagan soni, pagination
/// va pull-to-refresh.
class NotificationsScreen extends StatefulWidget {
  const NotificationsScreen({super.key, this.openTarget});

  /// Berilsa (push bildirishnoma bosilganda), ro'yxat yuklangach shu
  /// bildirishnoma topiladi va tafsilot ekrani ochiladi.
  final NotificationTarget? openTarget;

  @override
  State<NotificationsScreen> createState() => _NotificationsScreenState();
}

class _NotificationsScreenState extends State<NotificationsScreen> {
  late final NotificationsController _controller;

  @override
  void initState() {
    super.initState();
    final services = ServicesScope.of(context);
    // Ekranga kirilganda ro'yxat va badge soni serverdan yangilanadi.
    _controller = NotificationsController(
      services.notifications,
      services.unreadCount,
    );
    final firstLoad = _controller.refresh();
    final target = widget.openTarget;
    if (target != null) firstLoad.then((_) => _openTarget(target));
  }

  Future<void> _openTarget(NotificationTarget target) async {
    final item = await _controller.locate(target);
    if (!mounted) return;
    if (item != null) {
      _open(item.id);
      return;
    }
    // Ro'yxat umuman yuklanmagan bo'lsa, ekrandagi xato holati yetarli.
    if (_controller.error != null) return;
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(
        key: Key('push-target-not-found'),
        content: Text(
          "Bu bildirishnoma topilmadi. U o'chirilgan yoki sizga tegishli emas.",
        ),
      ),
    );
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  void _open(String id) {
    final item = _controller.itemById(id);
    if (item == null) return;
    Navigator.of(context).push(
      MaterialPageRoute<void>(
        builder: (_) =>
            NotificationDetailScreen(controller: _controller, initial: item),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final unreadCount = ServicesScope.of(context).unreadCount;
    return Scaffold(
      appBar: AppBar(
        title: const Text('Bildirishnomalar'),
        actions: [
          ListenableBuilder(
            listenable: unreadCount,
            builder: (context, _) {
              final count = unreadCount.count ?? 0;
              if (count == 0) return const SizedBox.shrink();
              return Padding(
                padding: const EdgeInsets.only(right: 12),
                child: Chip(
                  key: const Key('notifications-unread-count'),
                  visualDensity: VisualDensity.compact,
                  label: Text("$count ta o'qilmagan"),
                ),
              );
            },
          ),
        ],
      ),
      body: ListenableBuilder(
        listenable: _controller,
        builder: (context, _) => RefreshIndicator(
          key: const Key('notifications-refresh'),
          onRefresh: _controller.refresh,
          child: _buildBody(context),
        ),
      ),
    );
  }

  Widget _buildBody(BuildContext context) {
    final c = _controller;
    final items = c.items;

    if (items.isEmpty && c.isLoading) {
      return const CenteredScrollable(
        key: Key('notifications-loading'),
        child: CircularProgressIndicator(),
      );
    }

    if (items.isEmpty && c.error != null) {
      return CenteredScrollable(
        key: const Key('notifications-error'),
        child: StateMessage(
          icon: Icons.cloud_off,
          title: "Bildirishnomalarni yuklab bo'lmadi",
          subtitle: c.error!,
          action: FilledButton.tonal(
            key: const Key('notifications-retry'),
            onPressed: c.refresh,
            child: const Text('Qayta urinish'),
          ),
        ),
      );
    }

    if (items.isEmpty) {
      return const CenteredScrollable(
        key: Key('notifications-empty'),
        child: StateMessage(
          icon: Icons.notifications_off_outlined,
          title: "Bildirishnomalar yo'q",
          subtitle: "Yangi e'lonlar chiqqanda ular shu yerda ko'rinadi.",
        ),
      );
    }

    // Ro'yxat mavjud bo'lganda refresh xatosi yuqorida kichik ogohlantirish
    // sifatida ko'rsatiladi (ro'yxat yo'qolmaydi).
    final banner = c.error != null && !c.isLoading;
    final offset = banner ? 1 : 0;

    return ListView.separated(
      key: const Key('notifications-list'),
      physics: const AlwaysScrollableScrollPhysics(),
      padding: const EdgeInsets.fromLTRB(16, 8, 16, 24),
      itemCount: offset + items.length + 1,
      separatorBuilder: (_, _) => const SizedBox(height: 8),
      itemBuilder: (context, i) {
        if (banner && i == 0) {
          return _RefreshErrorBanner(message: c.error!, onRetry: c.refresh);
        }
        final index = i - offset;
        if (index == items.length) return _buildFooter();
        final item = items[index];
        return NotificationTile(item: item, onTap: () => _open(item.id));
      },
    );
  }

  /// Ro'yxat oxiri: keyingi sahifa yuklanishi, xatosi yoki hech narsa.
  Widget _buildFooter() {
    final c = _controller;
    if (c.loadMoreError != null) {
      return Padding(
        key: const Key('notifications-load-more-error'),
        padding: const EdgeInsets.symmetric(vertical: 8),
        child: Column(
          children: [
            Text(c.loadMoreError!, textAlign: TextAlign.center),
            const SizedBox(height: 8),
            OutlinedButton(
              key: const Key('notifications-load-more-retry'),
              onPressed: c.loadMore,
              child: const Text('Qayta urinish'),
            ),
          ],
        ),
      );
    }
    if (c.hasMore) {
      // Footer ekranga yaqinlashib qurilganda keyingi sahifa so'raladi
      // (cheksiz scroll; qisqa ro'yxatlarda ham ishlaydi).
      if (!c.isLoadingMore && !c.isLoading) {
        WidgetsBinding.instance.addPostFrameCallback((_) {
          if (mounted) c.loadMore();
        });
      }
      return const Padding(
        key: Key('notifications-loading-more'),
        padding: EdgeInsets.symmetric(vertical: 16),
        child: Center(child: CircularProgressIndicator()),
      );
    }
    return const SizedBox(key: Key('notifications-end'), height: 8);
  }
}

class _RefreshErrorBanner extends StatelessWidget {
  const _RefreshErrorBanner({required this.message, required this.onRetry});

  final String message;
  final VoidCallback onRetry;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Card(
      key: const Key('notifications-refresh-error'),
      margin: EdgeInsets.zero,
      color: scheme.errorContainer,
      child: ListTile(
        leading: Icon(Icons.error_outline, color: scheme.onErrorContainer),
        title: Text(message, style: TextStyle(color: scheme.onErrorContainer)),
        trailing: TextButton(
          onPressed: onRetry,
          child: const Text('Qayta urinish'),
        ),
      ),
    );
  }
}
