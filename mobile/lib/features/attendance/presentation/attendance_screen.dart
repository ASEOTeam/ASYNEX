import 'package:flutter/material.dart';

import '../../../core/di/services_scope.dart';
import '../../../core/widgets/state_views.dart';
import '../../timetable/presentation/uz_date_format.dart';
import '../application/attendance_controller.dart';
import '../data/attendance_models.dart';

/// Talabaning davomat tarixi: statistika (backend `summary`) va yozuvlar ro'yxati.
class AttendanceScreen extends StatefulWidget {
  const AttendanceScreen({super.key, this.clock});

  /// Testlar uchun "bugun" ni belgilash.
  final DateTime Function()? clock;

  @override
  State<AttendanceScreen> createState() => _AttendanceScreenState();
}

class _AttendanceScreenState extends State<AttendanceScreen> {
  late final AttendanceController _controller;
  late final DateTime Function() _clock = widget.clock ?? DateTime.now;

  @override
  void initState() {
    super.initState();
    _controller = AttendanceController(
      ServicesScope.of(context).attendance,
      clock: _clock,
    )..load();
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  Future<void> _pickRange() async {
    final now = _clock();
    final today = DateTime(now.year, now.month, now.day);
    final from = _controller.from;
    final to = _controller.to;
    final picked = await showDateRangePicker(
      context: context,
      firstDate: DateTime(2020),
      lastDate: today,
      currentDate: today,
      initialDateRange: from != null && to != null && !to.isAfter(today)
          ? DateTimeRange(start: from, end: to)
          : null,
      helpText: 'Davrni tanlang',
      cancelText: 'Bekor qilish',
      confirmText: 'Tanlash',
      saveText: 'Tanlash',
    );
    if (picked != null) {
      await _controller.selectRange(picked.start, picked.end);
    }
  }

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: _controller,
      builder: (context, _) => Scaffold(
        appBar: AppBar(title: const Text('Davomat')),
        body: Column(
          children: [
            _PeriodBar(
              selected: _controller.period,
              from: _controller.from,
              to: _controller.to,
              onSelect: _controller.selectPeriod,
              onPickRange: _pickRange,
            ),
            if (_controller.isLoading && _controller.history != null)
              const LinearProgressIndicator(minHeight: 2),
            Expanded(
              child: RefreshIndicator(
                key: const Key('attendance-refresh'),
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
    final history = _controller.history;

    if (_controller.isLoading && history == null) {
      return const CenteredScrollable(
        key: Key('attendance-loading'),
        child: CircularProgressIndicator(),
      );
    }

    final error = _controller.error;
    if (error != null) {
      return CenteredScrollable(
        key: const Key('attendance-error'),
        child: StateMessage(
          icon: Icons.cloud_off,
          title: "Davomatni yuklab bo'lmadi",
          subtitle: error,
          action: FilledButton.tonal(
            key: const Key('attendance-retry'),
            onPressed: _controller.load,
            child: const Text('Qayta urinish'),
          ),
        ),
      );
    }

    if (history == null || history.isEmpty) {
      return CenteredScrollable(
        key: const Key('attendance-empty'),
        child: StateMessage(
          icon: Icons.fact_check_outlined,
          title: "Davomat yozuvlari yo'q",
          subtitle: _controller.period == AttendancePeriod.all
              ? "O'qituvchilar davomatni belgilagach, shu yerda ko'rinadi."
              : "Tanlangan davrda belgilangan davomat yo'q.",
        ),
      );
    }

    // Yozuvlarni sana bo'yicha guruhlaymiz (backend tartibi saqlanadi).
    final items = <Widget>[
      AttendanceSummaryCard(count: history.count, summary: history.summary),
    ];
    DateTime? currentDate;
    for (final record in history.records) {
      if (record.lessonDate != currentDate) {
        currentDate = record.lessonDate;
        items.add(_DateHeader(date: currentDate));
      }
      items.add(AttendanceRecordCard(record: record));
    }

    return ListView.separated(
      key: const Key('attendance-list'),
      physics: const AlwaysScrollableScrollPhysics(),
      padding: const EdgeInsets.fromLTRB(16, 8, 16, 24),
      itemCount: items.length,
      separatorBuilder: (_, _) => const SizedBox(height: 8),
      itemBuilder: (_, i) => items[i],
    );
  }
}

class _PeriodBar extends StatelessWidget {
  const _PeriodBar({
    required this.selected,
    required this.from,
    required this.to,
    required this.onSelect,
    required this.onPickRange,
  });

  final AttendancePeriod selected;
  final DateTime? from;
  final DateTime? to;
  final ValueChanged<AttendancePeriod> onSelect;
  final VoidCallback onPickRange;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final rangeLabel = from != null && to != null
        ? '${UzDateFormat.dayMonthYear(from!)} – ${UzDateFormat.dayMonthYear(to!)}'
        : 'Butun davr';

    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 4, 16, 8),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SingleChildScrollView(
            scrollDirection: Axis.horizontal,
            child: Row(
              children: [
                for (final period in AttendancePeriod.values)
                  Padding(
                    padding: const EdgeInsets.only(right: 8),
                    child: ChoiceChip(
                      key: Key('period-${period.name}'),
                      // Oraliq chipida ikonka label ichida: tanlanganda
                      // avatar ustiga checkmark tushib xira ko'rinmasligi uchun.
                      label: period == AttendancePeriod.custom
                          ? Row(
                              mainAxisSize: MainAxisSize.min,
                              children: [
                                const Icon(Icons.date_range, size: 18),
                                const SizedBox(width: 6),
                                Text(period.label),
                              ],
                            )
                          : Text(period.label),
                      selected: period == selected,
                      onSelected: (_) => period == AttendancePeriod.custom
                          ? onPickRange()
                          : onSelect(period),
                    ),
                  ),
              ],
            ),
          ),
          const SizedBox(height: 4),
          Text(
            rangeLabel,
            key: const Key('attendance-range'),
            style: theme.textTheme.bodySmall?.copyWith(
              color: theme.colorScheme.onSurfaceVariant,
            ),
          ),
        ],
      ),
    );
  }
}

/// Backend `summary` ma'lumotlari: har bir holat bo'yicha darslar soni.
class AttendanceSummaryCard extends StatelessWidget {
  const AttendanceSummaryCard({
    super.key,
    required this.count,
    required this.summary,
  });

  final int count;
  final AttendanceSummary summary;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Card(
      key: const Key('attendance-summary'),
      margin: const EdgeInsets.only(bottom: 4),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Jami: $count ta dars',
              key: const Key('attendance-total'),
              style: theme.textTheme.titleMedium,
            ),
            const SizedBox(height: 12),
            Row(
              children: [
                for (final status in const [
                  AttendanceStatus.present,
                  AttendanceStatus.late,
                  AttendanceStatus.excused,
                  AttendanceStatus.absent,
                ])
                  Expanded(
                    child: _SummaryTile(
                      status: status,
                      value: summary.countOf(status),
                    ),
                  ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}

class _SummaryTile extends StatelessWidget {
  const _SummaryTile({required this.status, required this.value});

  final AttendanceStatus status;
  final int value;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final style = AttendanceStatusStyle.of(context, status);
    return Column(
      key: Key('summary-${status.apiValue}'),
      children: [
        Icon(style.icon, color: style.color),
        const SizedBox(height: 4),
        Text(
          '$value',
          style: theme.textTheme.titleLarge?.copyWith(
            fontWeight: FontWeight.w600,
          ),
        ),
        // Tor ekranda uzun nom ("Qatnashmagan") kesilmasdan kichrayadi.
        FittedBox(
          fit: BoxFit.scaleDown,
          child: Text(
            status.label,
            style: theme.textTheme.bodySmall?.copyWith(
              color: theme.colorScheme.onSurfaceVariant,
            ),
            maxLines: 1,
          ),
        ),
      ],
    );
  }
}

class _DateHeader extends StatelessWidget {
  const _DateHeader({required this.date});

  final DateTime date;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Padding(
      padding: const EdgeInsets.only(top: 8, left: 4),
      child: Text(
        '${UzDateFormat.weekday(date)}, ${UzDateFormat.dayMonthYear(date)}',
        style: theme.textTheme.labelLarge?.copyWith(
          color: theme.colorScheme.onSurfaceVariant,
        ),
      ),
    );
  }
}

/// Bitta davomat yozuvi — faqat API bergan maydonlar ko'rsatiladi.
class AttendanceRecordCard extends StatelessWidget {
  const AttendanceRecordCard({super.key, required this.record});

  final AttendanceRecord record;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    final muted = theme.textTheme.bodySmall?.copyWith(
      color: scheme.onSurfaceVariant,
    );
    final style = AttendanceStatusStyle.of(context, record.status);

    return Card(
      key: Key('attendance-${record.id}'),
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
                    record.startLabel,
                    style: theme.textTheme.titleMedium?.copyWith(
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  Text(record.endLabel, style: muted),
                  if (record.periodNumber > 0) ...[
                    const SizedBox(height: 6),
                    Text('${record.periodNumber}-para', style: muted),
                  ],
                ],
              ),
            ),
            Container(
              width: 3,
              height: 64,
              margin: const EdgeInsets.symmetric(horizontal: 12),
              decoration: BoxDecoration(
                color: style.color,
                borderRadius: BorderRadius.circular(2),
              ),
            ),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(record.subjectName, style: theme.textTheme.titleMedium),
                  if (record.subjectCode.isNotEmpty)
                    Text(record.subjectCode, style: muted),
                  if (record.roomCode.isNotEmpty) ...[
                    const SizedBox(height: 6),
                    Row(
                      children: [
                        const Icon(Icons.meeting_room_outlined, size: 16),
                        const SizedBox(width: 6),
                        Expanded(child: Text(record.roomCode)),
                      ],
                    ),
                  ],
                  const SizedBox(height: 8),
                  AttendanceStatusBadge(
                    key: Key('status-${record.id}'),
                    status: record.status,
                  ),
                  if (record.note.trim().isNotEmpty) ...[
                    const SizedBox(height: 6),
                    Text(
                      record.note,
                      style: theme.textTheme.bodySmall?.copyWith(
                        fontStyle: FontStyle.italic,
                      ),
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

/// Holat belgisi: rang + ikonka + matn (faqat rangga tayanmaslik uchun).
class AttendanceStatusBadge extends StatelessWidget {
  const AttendanceStatusBadge({super.key, required this.status});

  final AttendanceStatus status;

  @override
  Widget build(BuildContext context) {
    final style = AttendanceStatusStyle.of(context, status);
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: style.color.withValues(alpha: 0.14),
        borderRadius: BorderRadius.circular(999),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(style.icon, size: 16, color: style.color),
          const SizedBox(width: 6),
          Text(
            status.label,
            style: Theme.of(context).textTheme.labelLarge
                ?.copyWith(color: style.color, fontWeight: FontWeight.w600),
          ),
        ],
      ),
    );
  }
}

/// Har bir holat uchun rang va ikonka (yorug' va qorong'i mavzuga mos).
class AttendanceStatusStyle {
  const AttendanceStatusStyle(this.color, this.icon);

  final Color color;
  final IconData icon;

  static AttendanceStatusStyle of(
    BuildContext context,
    AttendanceStatus status,
  ) {
    final scheme = Theme.of(context).colorScheme;
    final dark = scheme.brightness == Brightness.dark;
    return switch (status) {
      AttendanceStatus.present => AttendanceStatusStyle(
        dark ? const Color(0xFF81C784) : const Color(0xFF2E7D32),
        Icons.check_circle,
      ),
      AttendanceStatus.late => AttendanceStatusStyle(
        dark ? const Color(0xFFFFB74D) : const Color(0xFFE65100),
        Icons.schedule,
      ),
      AttendanceStatus.excused => AttendanceStatusStyle(
        dark ? const Color(0xFF90CAF9) : const Color(0xFF1565C0),
        Icons.assignment_turned_in,
      ),
      AttendanceStatus.absent => AttendanceStatusStyle(
        scheme.error,
        Icons.cancel,
      ),
      AttendanceStatus.unknown => AttendanceStatusStyle(
        scheme.onSurfaceVariant,
        Icons.help_outline,
      ),
    };
  }
}
