/// `GET /me/grades/` javobi
/// (backend/apps/grading/views.py `StudentOwnGradesView` +
/// serializers.py `StudentCourseGradesSerializer`).
class GradesOverview {
  const GradesOverview({
    required this.count,
    required this.totalCreditsAwarded,
    required this.gpa,
    required this.courses,
  });

  final int count;
  final int totalCreditsAwarded;

  /// Backend hozircha har doim `null` qaytaradi (GPA qoidalari tasdiqlanmagan).
  /// Ilova GPA ni o'zi hisoblamaydi.
  final double? gpa;
  final List<CourseGrades> courses;

  bool get isEmpty => courses.isEmpty;

  /// Javobdagi kurslardan semestrlar ro'yxati (takrorlanmasdan, backend tartibida).
  List<AcademicTermOption> get terms {
    final seen = <String>{};
    final result = <AcademicTermOption>[];
    for (final c in courses) {
      if (c.academicTermId.isEmpty || !seen.add(c.academicTermId)) continue;
      result.add(
        AcademicTermOption(id: c.academicTermId, name: c.academicTermName),
      );
    }
    return result;
  }

  factory GradesOverview.fromJson(Map<String, dynamic> json) {
    final courses = ((json['courses'] as List?) ?? const [])
        .map((e) => CourseGrades.fromJson(e as Map<String, dynamic>))
        .toList();
    return GradesOverview(
      count: (json['count'] as num?)?.toInt() ?? courses.length,
      totalCreditsAwarded:
          (json['total_credits_awarded'] as num?)?.toInt() ?? 0,
      gpa: parseDecimal(json['gpa']),
      courses: courses,
    );
  }
}

class AcademicTermOption {
  const AcademicTermOption({required this.id, required this.name});

  final String id;
  final String name;

  @override
  bool operator ==(Object other) =>
      other is AcademicTermOption && other.id == id && other.name == name;

  @override
  int get hashCode => Object.hash(id, name);
}

/// Backenddagi `CourseEnrollment.EnrollmentStatus`.
enum EnrollmentStatus {
  active('active', 'Faol'),
  completed('completed', 'Yakunlangan'),
  dropped('dropped', 'Tark etilgan'),
  unknown('', "Noma'lum");

  const EnrollmentStatus(this.apiValue, this.label);

  final String apiValue;
  final String label;

  static EnrollmentStatus parse(Object? value) {
    for (final s in values) {
      if (s != unknown && s.apiValue == value) return s;
    }
    return unknown;
  }
}

class CourseGrades {
  const CourseGrades({
    required this.enrollmentId,
    required this.enrollmentStatus,
    required this.isActive,
    required this.enrollmentDate,
    required this.courseOfferingId,
    required this.courseOfferingCode,
    required this.subjectCode,
    required this.subjectName,
    required this.subjectCredits,
    required this.academicTermId,
    required this.academicTermName,
    required this.assessments,
    required this.finalGrade,
  });

  final String enrollmentId;
  final EnrollmentStatus enrollmentStatus;
  final bool isActive;
  final DateTime? enrollmentDate;
  final String courseOfferingId;
  final String courseOfferingCode;
  final String subjectCode;
  final String subjectName;

  /// Fan krediti (backendda ixtiyoriy).
  final int? subjectCredits;
  final String academicTermId;
  final String academicTermName;
  final List<AssessmentGrade> assessments;

  /// Yakuniy baho hali qo'yilmagan bo'lsa `null`.
  final FinalGrade? finalGrade;

  factory CourseGrades.fromJson(Map<String, dynamic> json) {
    final fg = json['final_grade'];
    return CourseGrades(
      enrollmentId: json['enrollment_id'].toString(),
      enrollmentStatus: EnrollmentStatus.parse(json['enrollment_status']),
      isActive: json['is_active'] == true,
      enrollmentDate: DateTime.tryParse(
        (json['enrollment_date'] as String?) ?? '',
      ),
      courseOfferingId: (json['course_offering_id'] ?? '').toString(),
      courseOfferingCode: (json['course_offering_code'] as String?) ?? '',
      subjectCode: (json['subject_code'] as String?) ?? '',
      subjectName: (json['subject_name'] as String?) ?? '',
      subjectCredits: (json['subject_credits'] as num?)?.toInt(),
      academicTermId: (json['academic_term_id'] ?? '').toString(),
      academicTermName: (json['academic_term_name'] as String?) ?? '',
      assessments: ((json['assessments'] as List?) ?? const [])
          .map((e) => AssessmentGrade.fromJson(e as Map<String, dynamic>))
          .toList(),
      finalGrade: fg is Map<String, dynamic> ? FinalGrade.fromJson(fg) : null,
    );
  }
}

class AssessmentGrade {
  const AssessmentGrade({
    required this.id,
    required this.assessmentId,
    required this.title,
    required this.type,
    required this.score,
    required this.maxScore,
    required this.feedback,
    required this.updatedAt,
  });

  final String id;
  final String assessmentId;
  final String title;

  /// Backend qiymati (`midterm`, `quiz`, ...); ko'rsatish uchun [typeLabel].
  final String type;
  final double? score;
  final double? maxScore;
  final String feedback;
  final DateTime? updatedAt;

  String get typeLabel => assessmentTypeLabel(type);

  /// 0..1 oralig'ida (progress bar uchun); hisoblab bo'lmasa `null`.
  double? get ratio {
    final s = score, m = maxScore;
    if (s == null || m == null || m <= 0) return null;
    return (s / m).clamp(0.0, 1.0);
  }

  factory AssessmentGrade.fromJson(Map<String, dynamic> json) =>
      AssessmentGrade(
        id: json['id'].toString(),
        assessmentId: (json['assessment_id'] ?? '').toString(),
        title: (json['assessment_title'] as String?) ?? '',
        type: (json['assessment_type'] as String?) ?? '',
        score: parseDecimal(json['score']),
        maxScore: parseDecimal(json['max_score']),
        feedback: (json['feedback'] as String?) ?? '',
        updatedAt: DateTime.tryParse((json['updated_at'] as String?) ?? ''),
      );
}

class FinalGrade {
  const FinalGrade({
    required this.id,
    required this.numericScore,
    required this.letterGrade,
    required this.creditsAwarded,
    required this.note,
    required this.updatedAt,
  });

  final String id;
  final double? numericScore;
  final String letterGrade;
  final int? creditsAwarded;
  final String note;
  final DateTime? updatedAt;

  factory FinalGrade.fromJson(Map<String, dynamic> json) => FinalGrade(
    id: json['id'].toString(),
    numericScore: parseDecimal(json['numeric_score']),
    letterGrade: (json['letter_grade'] as String?) ?? '',
    creditsAwarded: (json['credits_awarded'] as num?)?.toInt(),
    note: (json['note'] as String?) ?? '',
    updatedAt: DateTime.tryParse((json['updated_at'] as String?) ?? ''),
  );
}

/// DRF `DecimalField` satr (`"27.50"`) qaytaradi; son yoki `null` ham bo'lishi mumkin.
double? parseDecimal(Object? value) {
  if (value is num) return value.toDouble();
  if (value is String) return double.tryParse(value);
  return null;
}

/// `27.50` → `27.5`, `30.00` → `30`.
String formatScore(double value) {
  final fixed = value.toStringAsFixed(2);
  return fixed.replaceFirst(RegExp(r'\.?0+$'), '');
}

/// Backenddagi `Assessment.AssessmentType` uchun o'zbekcha nom.
String assessmentTypeLabel(String type) => switch (type) {
  'assignment' => 'Topshiriq',
  'quiz' => 'Test (quiz)',
  'midterm' => 'Oraliq nazorat',
  'final' => 'Yakuniy imtihon',
  'project' => 'Loyiha',
  'lab' => 'Laboratoriya ishi',
  'other' => 'Boshqa',
  _ => type,
};
