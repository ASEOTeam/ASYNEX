import 'package:flutter/material.dart';

import '../../../core/di/services_scope.dart';
import '../../../core/widgets/state_views.dart';
import '../../timetable/presentation/uz_date_format.dart';
import '../application/grades_controller.dart';
import '../data/grades_models.dart';

/// Talabaning baholari: umumiy ko'rsatkichlar, kurslar, oraliq va yakuniy baholar.
class GradesScreen extends StatefulWidget {
  const GradesScreen({super.key});

  @override
  State<GradesScreen> createState() => _GradesScreenState();
}

class _GradesScreenState extends State<GradesScreen> {
  late final GradesController _controller;

  @override
  void initState() {
    super.initState();
    _controller = GradesController(ServicesScope.of(context).grades)..load();
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: _controller,
      builder: (context, _) => Scaffold(
        appBar: AppBar(title: const Text('Baholar')),
        body: Column(
          children: [
            if (_controller.terms.isNotEmpty)
              _TermBar(
                terms: _controller.terms,
                selectedId: _controller.selectedTermId,
                onSelect: _controller.selectTerm,
              ),
            if (_controller.isLoading && _controller.overview != null)
              const LinearProgressIndicator(minHeight: 2),
            Expanded(
              child: RefreshIndicator(
                key: const Key('grades-refresh'),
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
    final overview = _controller.overview;

    if (_controller.isLoading && overview == null) {
      return const CenteredScrollable(
        key: Key('grades-loading'),
        child: CircularProgressIndicator(),
      );
    }

    final error = _controller.error;
    if (error != null) {
      return CenteredScrollable(
        key: const Key('grades-error'),
        child: StateMessage(
          icon: Icons.cloud_off,
          title: "Baholarni yuklab bo'lmadi",
          subtitle: error,
          action: FilledButton.tonal(
            key: const Key('grades-retry'),
            onPressed: _controller.load,
            child: const Text('Qayta urinish'),
          ),
        ),
      );
    }

    if (overview == null || overview.isEmpty) {
      return CenteredScrollable(
        key: const Key('grades-empty'),
        child: StateMessage(
          icon: Icons.school_outlined,
          title: "Baholar hali yo'q",
          subtitle: _controller.selectedTermId == null
              ? "Kurslarga yozilganingizdan so'ng baholar shu yerda ko'rinadi."
              : "Tanlangan semestrda kurs yoki baho topilmadi.",
        ),
      );
    }

    return ListView.separated(
      key: const Key('grades-list'),
      physics: const AlwaysScrollableScrollPhysics(),
      padding: const EdgeInsets.fromLTRB(16, 8, 16, 24),
      itemCount: overview.courses.length + 1,
      separatorBuilder: (_, _) => const SizedBox(height: 12),
      itemBuilder: (_, i) => i == 0
          ? GradesOverviewCard(overview: overview)
          : CourseGradesCard(course: overview.courses[i - 1]),
    );
  }
}

class _TermBar extends StatelessWidget {
  const _TermBar({
    required this.terms,
    required this.selectedId,
    required this.onSelect,
  });

  final List<AcademicTermOption> terms;
  final String? selectedId;
  final ValueChanged<String?> onSelect;

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      padding: const EdgeInsets.fromLTRB(16, 4, 16, 8),
      child: Row(
        children: [
          Padding(
            padding: const EdgeInsets.only(right: 8),
            child: ChoiceChip(
              key: const Key('term-all'),
              label: const Text('Barcha semestrlar'),
              selected: selectedId == null,
              onSelected: (_) => onSelect(null),
            ),
          ),
          for (final term in terms)
            Padding(
              padding: const EdgeInsets.only(right: 8),
              child: ChoiceChip(
                key: Key('term-${term.id}'),
                label: Text(term.name.isEmpty ? 'Semestr' : term.name),
                selected: selectedId == term.id,
                onSelected: (_) => onSelect(term.id),
              ),
            ),
        ],
      ),
    );
  }
}

/// Umumiy ko'rsatkichlar: kurslar soni, olingan kreditlar va (bo'lsa) GPA.
class GradesOverviewCard extends StatelessWidget {
  const GradesOverviewCard({super.key, required this.overview});

  final GradesOverview overview;

  @override
  Widget build(BuildContext context) {
    final gpa = overview.gpa;
    return Card(
      key: const Key('grades-overview'),
      margin: EdgeInsets.zero,
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 16, horizontal: 8),
        child: Row(
          children: [
            Expanded(
              child: _Metric(
                key: const Key('metric-courses'),
                icon: Icons.menu_book_outlined,
                value: '${overview.count}',
                label: 'Kurslar',
              ),
            ),
            Expanded(
              child: _Metric(
                key: const Key('metric-credits'),
                icon: Icons.workspace_premium_outlined,
                value: '${overview.totalCreditsAwarded}',
                label: 'Olingan kredit',
              ),
            ),
            // GPA faqat backend haqiqiy qiymat qaytarganda ko'rsatiladi.
            if (gpa != null)
              Expanded(
                child: _Metric(
                  key: const Key('metric-gpa'),
                  icon: Icons.insights_outlined,
                  value: gpa.toStringAsFixed(2),
                  label: 'GPA',
                ),
              ),
          ],
        ),
      ),
    );
  }
}

class _Metric extends StatelessWidget {
  const _Metric({
    super.key,
    required this.icon,
    required this.value,
    required this.label,
  });

  final IconData icon;
  final String value;
  final String label;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Column(
      children: [
        Icon(icon, color: theme.colorScheme.primary),
        const SizedBox(height: 4),
        Text(
          value,
          style: theme.textTheme.titleLarge?.copyWith(
            fontWeight: FontWeight.w600,
          ),
        ),
        FittedBox(
          fit: BoxFit.scaleDown,
          child: Text(
            label,
            maxLines: 1,
            style: theme.textTheme.bodySmall?.copyWith(
              color: theme.colorScheme.onSurfaceVariant,
            ),
          ),
        ),
      ],
    );
  }
}

/// Bitta kurs: ma'lumotlari, yakuniy natija va oraliq baholar.
class CourseGradesCard extends StatelessWidget {
  const CourseGradesCard({super.key, required this.course});

  final CourseGrades course;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final muted = theme.textTheme.bodySmall?.copyWith(
      color: theme.colorScheme.onSurfaceVariant,
    );
    final codes = [
      course.subjectCode,
      course.courseOfferingCode,
    ].where((s) => s.isNotEmpty).join(' · ');

    return Card(
      key: Key('course-${course.enrollmentId}'),
      margin: EdgeInsets.zero,
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(course.subjectName, style: theme.textTheme.titleMedium),
            if (codes.isNotEmpty) Text(codes, style: muted),
            const SizedBox(height: 8),
            Wrap(
              spacing: 6,
              runSpacing: 6,
              children: [
                if (course.academicTermName.isNotEmpty)
                  _Tag(
                    icon: Icons.event_note_outlined,
                    text: course.academicTermName,
                  ),
                if (course.subjectCredits != null)
                  _Tag(
                    icon: Icons.workspace_premium_outlined,
                    text: '${course.subjectCredits} kredit',
                  ),
                _Tag(
                  key: Key('enrollment-${course.enrollmentId}'),
                  icon: _enrollmentIcon(course.enrollmentStatus),
                  text: course.enrollmentStatus.label,
                ),
              ],
            ),
            const SizedBox(height: 12),
            _FinalGradeSection(
              key: Key('final-${course.enrollmentId}'),
              finalGrade: course.finalGrade,
            ),
            const SizedBox(height: 12),
            Text('Oraliq baholar', style: theme.textTheme.titleSmall),
            const SizedBox(height: 4),
            if (course.assessments.isEmpty)
              Padding(
                padding: const EdgeInsets.symmetric(vertical: 4),
                child: Text(
                  'Baholar hali kiritilmagan',
                  key: Key('no-assessments-${course.enrollmentId}'),
                  style: muted,
                ),
              )
            else
              for (final a in course.assessments) AssessmentTile(assessment: a),
          ],
        ),
      ),
    );
  }

  static IconData _enrollmentIcon(EnrollmentStatus s) => switch (s) {
    EnrollmentStatus.active => Icons.play_circle_outline,
    EnrollmentStatus.completed => Icons.task_alt,
    EnrollmentStatus.dropped => Icons.block,
    EnrollmentStatus.unknown => Icons.help_outline,
  };
}

class _Tag extends StatelessWidget {
  const _Tag({super.key, required this.icon, required this.text});

  final IconData icon;
  final String text;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: scheme.surfaceContainerHighest,
        borderRadius: BorderRadius.circular(8),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 14, color: scheme.onSurfaceVariant),
          const SizedBox(width: 4),
          Text(text, style: Theme.of(context).textTheme.labelMedium),
        ],
      ),
    );
  }
}

class _FinalGradeSection extends StatelessWidget {
  const _FinalGradeSection({super.key, required this.finalGrade});

  final FinalGrade? finalGrade;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    final fg = finalGrade;

    if (fg == null) {
      return Container(
        width: double.infinity,
        padding: const EdgeInsets.all(12),
        decoration: BoxDecoration(
          border: Border.all(color: scheme.outlineVariant),
          borderRadius: BorderRadius.circular(12),
        ),
        child: Row(
          children: [
            Icon(Icons.hourglass_empty, size: 18, color: scheme.outline),
            const SizedBox(width: 8),
            Expanded(
              child: Text(
                "Yakuniy baho hali qo'yilmagan",
                style: theme.textTheme.bodyMedium?.copyWith(
                  color: scheme.onSurfaceVariant,
                ),
              ),
            ),
          ],
        ),
      );
    }

    final details = [
      if (fg.numericScore != null) 'Ball: ${formatScore(fg.numericScore!)}',
      if (fg.creditsAwarded != null) 'Kredit: ${fg.creditsAwarded}',
    ];

    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: scheme.primaryContainer,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            width: 52,
            height: 52,
            alignment: Alignment.center,
            decoration: BoxDecoration(
              color: scheme.primary,
              borderRadius: BorderRadius.circular(12),
            ),
            child: FittedBox(
              fit: BoxFit.scaleDown,
              child: Padding(
                padding: const EdgeInsets.all(6),
                child: Text(
                  fg.letterGrade.isNotEmpty
                      ? fg.letterGrade
                      : (fg.numericScore != null
                            ? formatScore(fg.numericScore!)
                            : '—'),
                  style: theme.textTheme.titleLarge?.copyWith(
                    color: scheme.onPrimary,
                    fontWeight: FontWeight.w700,
                  ),
                ),
              ),
            ),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Yakuniy natija',
                  style: theme.textTheme.titleSmall?.copyWith(
                    color: scheme.onPrimaryContainer,
                  ),
                ),
                if (details.isNotEmpty)
                  Text(
                    details.join(' · '),
                    style: theme.textTheme.bodyMedium?.copyWith(
                      color: scheme.onPrimaryContainer,
                    ),
                  ),
                if (fg.note.trim().isNotEmpty)
                  Padding(
                    padding: const EdgeInsets.only(top: 4),
                    child: Text(
                      fg.note,
                      style: theme.textTheme.bodySmall?.copyWith(
                        color: scheme.onPrimaryContainer,
                        fontStyle: FontStyle.italic,
                      ),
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

/// Bitta oraliq baho: nomi, turi, ball / maksimal ball, izoh va sana.
class AssessmentTile extends StatelessWidget {
  const AssessmentTile({super.key, required this.assessment});

  final AssessmentGrade assessment;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    final muted = theme.textTheme.bodySmall?.copyWith(
      color: scheme.onSurfaceVariant,
    );
    final a = assessment;
    final scoreText = [
      a.score != null ? formatScore(a.score!) : '—',
      if (a.maxScore != null) formatScore(a.maxScore!),
    ].join(' / ');
    final updated = a.updatedAt?.toLocal();

    return Padding(
      key: Key('assessment-${a.id}'),
      padding: const EdgeInsets.symmetric(vertical: 8),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(a.title, style: theme.textTheme.bodyLarge),
                    if (a.typeLabel.isNotEmpty) Text(a.typeLabel, style: muted),
                  ],
                ),
              ),
              const SizedBox(width: 12),
              Text(
                scoreText,
                key: Key('score-${a.id}'),
                style: theme.textTheme.titleMedium?.copyWith(
                  fontWeight: FontWeight.w600,
                ),
              ),
            ],
          ),
          if (a.ratio != null) ...[
            const SizedBox(height: 6),
            ClipRRect(
              borderRadius: BorderRadius.circular(4),
              child: LinearProgressIndicator(
                value: a.ratio,
                minHeight: 6,
                backgroundColor: scheme.surfaceContainerHighest,
              ),
            ),
          ],
          if (a.feedback.trim().isNotEmpty) ...[
            const SizedBox(height: 6),
            Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Icon(
                  Icons.chat_bubble_outline,
                  size: 14,
                  color: scheme.onSurfaceVariant,
                ),
                const SizedBox(width: 6),
                Expanded(
                  child: Text(
                    a.feedback,
                    style: theme.textTheme.bodySmall?.copyWith(
                      fontStyle: FontStyle.italic,
                    ),
                  ),
                ),
              ],
            ),
          ],
          if (updated != null) ...[
            const SizedBox(height: 4),
            Text(
              'Yangilangan: ${UzDateFormat.dayMonthYear(updated)}',
              style: muted,
            ),
          ],
        ],
      ),
    );
  }
}
