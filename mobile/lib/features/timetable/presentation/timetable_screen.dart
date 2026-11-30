import 'package:flutter/material.dart';

import '../../../core/di/services_scope.dart';
import '../application/timetable_controller.dart';
import '../data/timetable_models.dart';
import 'uz_date_format.dart';

/// Talabaning kunlik dars jadvali.
class TimetableScreen extends StatefulWidget {
  const TimetableScreen({super.key, this.clock});

  /// Testlar uchun "bugun" ni belgilash.
  final DateTime Function()? clock;

  @override
  State<TimetableScreen> createState() => _TimetableScreenState();
}

class _TimetableScreenState extends State<TimetableScreen> {
  late final TimetableController _controller;

  @override
  void initState() {
    super.initState();
    _controller = TimetableController(
      ServicesScope.of(context).timetable,
      clock: widget.clock,
    )..load();
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  Future<void> _pickDate() async {
    final picked = await showDatePicker(
      context: context,
      initialDate: _controller.date,
      firstDate: DateTime(2020),
      lastDate: DateTime(2035, 12, 31),
      helpText: 'Sanani tanlang',
      cancelText: 'Bekor qilish',
      confirmText: 'Tanlash',
    );
    if (picked != null) await _controller.selectDate(picked);
  }

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: _controller,
      builder: (context, _) => Scaffold(
        appBar: AppBar(
          title: const Text('Dars jadvali'),
          actions: [
            if (!_controller.isToday)
              TextButton(
                key: const Key('today-button'),
                onPressed: _controller.goToToday,
                child: const Text('Bugun'),
              ),
          ],
        ),
        body: Column(
          children: [
            _DateBar(
              date: _controller.date,
              isToday: _controller.isToday,
              onPrevious: _controller.previousDay,
              onNext: _controller.nextDay,
              onPick: _pickDate,
            ),
            if (_controller.isLoading && _controller.timetable != null)
              const LinearProgressIndicator(minHeight: 2),
            Expanded(
              child: RefreshIndicator(
                key: const Key('timetable-refresh'),
                onRefresh: _controller.load,
                child: _buildBody(context),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildBody(BuildContext context) {
    final timetable = _controller.timetable;

    if (_controller.isLoading && timetable == null) {
      return const _CenteredScrollable(
        key: Key('timetable-loading'),
        child: CircularProgressIndicator(),
      );
    }

    final error = _controller.error;
    if (error != null) {
      return _CenteredScrollable(
        key: const Key('timetable-error'),
        child: _Message(
          icon: Icons.cloud_off,
          title: "Jadvalni yuklab bo'lmadi",
          subtitle: error,
          action: FilledButton.tonal(
            key: const Key('timetable-retry'),
            onPressed: _controller.load,
            child: const Text('Qayta urinish'),
          ),
        ),
      );
    }

    if (timetable == null || timetable.isEmpty) {
      return const _CenteredScrollable(
        key: Key('timetable-empty'),
        child: _Message(
          icon: Icons.event_available,
          title: "Bu kunda dars yo'q",
          subtitle: "Boshqa sanani tanlang yoki keyinroq qayta tekshiring.",
        ),
      );
    }

    return ListView.separated(
      key: const Key('timetable-list'),
      physics: const AlwaysScrollableScrollPhysics(),
      padding: const EdgeInsets.fromLTRB(16, 8, 16, 24),
      itemCount: timetable.lessons.length,
      separatorBuilder: (_, _) => const SizedBox(height: 12),
      itemBuilder: (_, i) => LessonCard(lesson: timetable.lessons[i]),
    );
  }
}

class _DateBar extends StatelessWidget {
  const _DateBar({
    required this.date,
    required this.isToday,
    required this.onPrevious,
    required this.onNext,
    required this.onPick,
  });

  final DateTime date;
  final bool isToday;
  final VoidCallback onPrevious;
  final VoidCallback onNext;
  final VoidCallback onPick;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 4, vertical: 4),
      child: Row(
        children: [
          IconButton(
            key: const Key('previous-day-button'),
            tooltip: 'Oldingi kun',
            onPressed: onPrevious,
            icon: const Icon(Icons.chevron_left),
          ),
          Expanded(
            child: InkWell(
              key: const Key('pick-date-button'),
              borderRadius: BorderRadius.circular(12),
              onTap: onPick,
              child: Padding(
                padding: const EdgeInsets.symmetric(vertical: 8),
                child: Column(
                  children: [
                    Text(
                      UzDateFormat.weekday(date) + (isToday ? ' · Bugun' : ''),
                      key: const Key('selected-weekday'),
                      style: theme.textTheme.titleMedium,
                    ),
                    const SizedBox(height: 2),
                    Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Text(
                          UzDateFormat.dayMonthYear(date),
                          key: const Key('selected-date'),
                          style: theme.textTheme.bodyMedium?.copyWith(
                            color: theme.colorScheme.onSurfaceVariant,
                          ),
                        ),
                        const SizedBox(width: 4),
                        Icon(
                          Icons.calendar_month,
                          size: 16,
                          color: theme.colorScheme.onSurfaceVariant,
                        ),
                      ],
                    ),
                  ],
                ),
              ),
            ),
          ),
          IconButton(
            key: const Key('next-day-button'),
            tooltip: 'Keyingi kun',
            onPressed: onNext,
            icon: const Icon(Icons.chevron_right),
          ),
        ],
      ),
    );
  }
}

/// Bitta dars kartasi — faqat API bergan maydonlar ko'rsatiladi.
class LessonCard extends StatelessWidget {
  const LessonCard({super.key, required this.lesson});

  final Lesson lesson;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    final muted = theme.textTheme.bodySmall?.copyWith(
      color: scheme.onSurfaceVariant,
    );

    return Card(
      key: Key('lesson-${lesson.id}'),
      margin: EdgeInsets.zero,
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            SizedBox(
              width: 56,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    lesson.startLabel,
                    style: theme.textTheme.titleMedium?.copyWith(
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  Text(lesson.endLabel, style: muted),
                  if (lesson.periodNumber > 0) ...[
                    const SizedBox(height: 6),
                    Text('${lesson.periodNumber}-para', style: muted),
                  ],
                ],
              ),
            ),
            Container(
              width: 3,
              height: 64,
              margin: const EdgeInsets.symmetric(horizontal: 12),
              decoration: BoxDecoration(
                color: scheme.primary,
                borderRadius: BorderRadius.circular(2),
              ),
            ),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(lesson.subject.name, style: theme.textTheme.titleMedium),
                  if (lesson.subject.code.isNotEmpty)
                    Text(lesson.subject.code, style: muted),
                  const SizedBox(height: 8),
                  if (lesson.teacherNames.isNotEmpty)
                    _InfoRow(
                      icon: Icons.person_outline,
                      text: lesson.teacherNames.join(', '),
                    ),
                  if (lesson.room.label.isNotEmpty)
                    _InfoRow(
                      icon: Icons.meeting_room_outlined,
                      text: lesson.room.label,
                    ),
                  if (lesson.academicGroupCodes.isNotEmpty) ...[
                    const SizedBox(height: 6),
                    Wrap(
                      spacing: 6,
                      runSpacing: 6,
                      children: [
                        for (final code in lesson.academicGroupCodes)
                          Chip(
                            label: Text(code),
                            visualDensity: VisualDensity.compact,
                            materialTapTargetSize:
                                MaterialTapTargetSize.shrinkWrap,
                          ),
                      ],
                    ),
                  ],
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _InfoRow extends StatelessWidget {
  const _InfoRow({required this.icon, required this.text});

  final IconData icon;
  final String text;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(top: 2),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(icon, size: 16),
          const SizedBox(width: 6),
          Expanded(child: Text(text)),
        ],
      ),
    );
  }
}

/// Bo'sh/xato holatlarda ham pull-to-refresh ishlashi uchun scroll qilinadigan markaz.
class _CenteredScrollable extends StatelessWidget {
  const _CenteredScrollable({super.key, required this.child});

  final Widget child;

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(
      builder: (context, constraints) => SingleChildScrollView(
        physics: const AlwaysScrollableScrollPhysics(),
        child: ConstrainedBox(
          constraints: BoxConstraints(minHeight: constraints.maxHeight),
          child: Center(
            child: Padding(padding: const EdgeInsets.all(24), child: child),
          ),
        ),
      ),
    );
  }
}

class _Message extends StatelessWidget {
  const _Message({
    required this.icon,
    required this.title,
    required this.subtitle,
    this.action,
  });

  final IconData icon;
  final String title;
  final String subtitle;
  final Widget? action;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon, size: 48, color: theme.colorScheme.onSurfaceVariant),
        const SizedBox(height: 12),
        Text(
          title,
          style: theme.textTheme.titleMedium,
          textAlign: TextAlign.center,
        ),
        const SizedBox(height: 4),
        Text(
          subtitle,
          textAlign: TextAlign.center,
          style: theme.textTheme.bodyMedium?.copyWith(
            color: theme.colorScheme.onSurfaceVariant,
          ),
        ),
        if (action != null) ...[const SizedBox(height: 16), action!],
      ],
    );
  }
}
