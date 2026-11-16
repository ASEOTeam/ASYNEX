from django.contrib.auth import get_user_model
from django.core.exceptions import ObjectDoesNotExist
from rest_framework import serializers
from apps.academics.models import AcademicTerm, CourseEnrollment, CourseOffering
from apps.grading.models import Assessment, FinalGrade, GradeRecord

User = get_user_model()


class CreateAssessmentSerializer(serializers.Serializer):
    """
    Validates input for `POST /api/v1/grading/assessments/`.
    Supports `course_offering` (or `course_offering_id` / `course_id`),
    `title`, `assessment_type`, `max_score`, and optional `due_date`.
    """

    course_offering = serializers.PrimaryKeyRelatedField(
        queryset=CourseOffering.objects.select_related(
            "subject",
            "academic_term",
        ).all(),
        required=True,
    )
    title = serializers.CharField(max_length=150, required=True)
    assessment_type = serializers.ChoiceField(
        choices=Assessment.AssessmentType.choices,
        default=Assessment.AssessmentType.ASSIGNMENT,
        required=False,
    )
    max_score = serializers.DecimalField(
        max_digits=7,
        decimal_places=2,
        required=True,
    )
    due_date = serializers.DateField(
        required=False,
        allow_null=True,
        default=None,
        input_formats=["%Y-%m-%d"],
    )

    def to_internal_value(self, data):
        if isinstance(data, dict):
            mutable = dict(data)
            if "course_offering" not in mutable:
                if "course_offering_id" in mutable:
                    mutable["course_offering"] = mutable.pop("course_offering_id")
                elif "course_id" in mutable:
                    mutable["course_offering"] = mutable.pop("course_id")
            data = mutable
        return super().to_internal_value(data)


class AssessmentResponseSerializer(serializers.ModelSerializer):
    course_offering_code = serializers.CharField(
        source="course_offering.code",
        read_only=True,
    )
    subject_code = serializers.CharField(
        source="course_offering.subject.code",
        read_only=True,
    )
    subject_name = serializers.CharField(
        source="course_offering.subject.name",
        read_only=True,
    )
    academic_term_id = serializers.UUIDField(
        source="course_offering.academic_term_id",
        read_only=True,
    )
    academic_term_name = serializers.CharField(
        source="course_offering.academic_term.name",
        read_only=True,
    )

    class Meta:
        model = Assessment
        fields = (
            "id",
            "course_offering",
            "course_offering_code",
            "subject_code",
            "subject_name",
            "academic_term_id",
            "academic_term_name",
            "title",
            "assessment_type",
            "max_score",
            "due_date",
            "is_active",
            "created_by",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class BatchAssessmentGradeItemSerializer(serializers.Serializer):
    """
    Validates a single student score item in
    `PUT /api/v1/grading/assessments/{assessment_id}/grades/`.
    """

    student = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        required=False,
        allow_null=True,
        default=None,
    )
    enrollment = serializers.PrimaryKeyRelatedField(
        queryset=CourseEnrollment.objects.select_related(
            "student",
            "course_offering",
        ).all(),
        required=False,
        allow_null=True,
        default=None,
    )
    score = serializers.DecimalField(
        max_digits=7,
        decimal_places=2,
        required=True,
    )
    feedback = serializers.CharField(
        required=False,
        allow_blank=True,
        default="",
    )

    def to_internal_value(self, data):
        if isinstance(data, dict):
            mutable = dict(data)
            if "student" not in mutable and "student_id" in mutable:
                mutable["student"] = mutable.pop("student_id")
            if "enrollment" not in mutable and "enrollment_id" in mutable:
                mutable["enrollment"] = mutable.pop("enrollment_id")
            data = mutable
        return super().to_internal_value(data)

    def validate(self, attrs):
        if attrs.get("student") is None and attrs.get("enrollment") is None:
            raise serializers.ValidationError(
                "Either 'student' (or 'student_id') or 'enrollment' "
                "(or 'enrollment_id') is required."
            )
        return attrs


class BatchAssessmentGradeSerializer(serializers.Serializer):
    """
    Validates batch or single grade payload for
    `PUT /api/v1/grading/assessments/{assessment_id}/grades/`.
    Accepts `{"grades": [...]}`, `{"records": [...]}`, or a single grade item dict.
    """

    grades = BatchAssessmentGradeItemSerializer(many=True, allow_empty=False)

    def to_internal_value(self, data):
        if isinstance(data, dict):
            mutable = dict(data)
            if "grades" not in mutable:
                if "records" in mutable:
                    mutable["grades"] = mutable.pop("records")
                elif any(
                    k in mutable
                    for k in (
                        "student",
                        "student_id",
                        "enrollment",
                        "enrollment_id",
                        "score",
                    )
                ):
                    mutable = {"grades": [mutable]}
            data = mutable
        return super().to_internal_value(data)


class GradeRecordResponseSerializer(serializers.ModelSerializer):
    assessment_title = serializers.CharField(
        source="assessment.title",
        read_only=True,
    )
    assessment_type = serializers.CharField(
        source="assessment.assessment_type",
        read_only=True,
    )
    max_score = serializers.DecimalField(
        source="assessment.max_score",
        max_digits=7,
        decimal_places=2,
        read_only=True,
    )
    login_id = serializers.CharField(
        source="student.login_id",
        read_only=True,
    )
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = GradeRecord
        fields = (
            "id",
            "assessment",
            "assessment_title",
            "assessment_type",
            "max_score",
            "enrollment",
            "student",
            "login_id",
            "full_name",
            "score",
            "feedback",
            "graded_by",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields

    def get_full_name(self, obj: GradeRecord) -> str:
        full_name = f"{obj.student.first_name} {obj.student.last_name}".strip()
        return full_name if full_name else obj.student.login_id


class BatchFinalGradeItemSerializer(serializers.Serializer):
    """
    Validates a single student final grade item in
    `PUT /api/v1/grading/courses/{course_id}/final-grades/`.
    """

    student = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        required=False,
        allow_null=True,
        default=None,
    )
    enrollment = serializers.PrimaryKeyRelatedField(
        queryset=CourseEnrollment.objects.select_related(
            "student",
            "course_offering",
        ).all(),
        required=False,
        allow_null=True,
        default=None,
    )
    numeric_score = serializers.DecimalField(
        max_digits=7,
        decimal_places=2,
        required=False,
        allow_null=True,
        default=None,
    )
    letter_grade = serializers.CharField(
        max_length=16,
        required=False,
        allow_blank=True,
        default="",
    )
    credits_awarded = serializers.IntegerField(
        required=False,
        allow_null=True,
        min_value=0,
        default=None,
    )
    note = serializers.CharField(
        required=False,
        allow_blank=True,
        default="",
    )

    def to_internal_value(self, data):
        if isinstance(data, dict):
            mutable = dict(data)
            if "student" not in mutable and "student_id" in mutable:
                mutable["student"] = mutable.pop("student_id")
            if "enrollment" not in mutable and "enrollment_id" in mutable:
                mutable["enrollment"] = mutable.pop("enrollment_id")
            data = mutable
        return super().to_internal_value(data)

    def validate(self, attrs):
        if attrs.get("student") is None and attrs.get("enrollment") is None:
            raise serializers.ValidationError(
                "Either 'student' (or 'student_id') or 'enrollment' "
                "(or 'enrollment_id') is required."
            )
        if attrs.get("numeric_score") is None and not (
            attrs.get("letter_grade") or ""
        ).strip():
            raise serializers.ValidationError(
                "At least one of 'numeric_score' or 'letter_grade' must be provided."
            )
        return attrs


class BatchFinalGradeSerializer(serializers.Serializer):
    """
    Validates batch or single final grade payload for
    `PUT /api/v1/grading/courses/{course_id}/final-grades/`.
    Accepts `{"final_grades": [...]}`, `{"grades": [...]}`, `{"records": [...]}`,
    or a single final grade item dict.
    """

    final_grades = BatchFinalGradeItemSerializer(many=True, allow_empty=False)

    def to_internal_value(self, data):
        if isinstance(data, dict):
            mutable = dict(data)
            if "final_grades" not in mutable:
                if "grades" in mutable:
                    mutable["final_grades"] = mutable.pop("grades")
                elif "records" in mutable:
                    mutable["final_grades"] = mutable.pop("records")
                elif any(
                    k in mutable
                    for k in (
                        "student",
                        "student_id",
                        "enrollment",
                        "enrollment_id",
                        "numeric_score",
                        "letter_grade",
                        "credits_awarded",
                    )
                ):
                    mutable = {"final_grades": [mutable]}
            data = mutable
        return super().to_internal_value(data)


class FinalGradeResponseSerializer(serializers.ModelSerializer):
    course_offering_code = serializers.CharField(
        source="course_offering.code",
        read_only=True,
    )
    login_id = serializers.CharField(
        source="student.login_id",
        read_only=True,
    )
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = FinalGrade
        fields = (
            "id",
            "course_offering",
            "course_offering_code",
            "enrollment",
            "student",
            "login_id",
            "full_name",
            "numeric_score",
            "letter_grade",
            "credits_awarded",
            "note",
            "awarded_by",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields

    def get_full_name(self, obj: FinalGrade) -> str:
        full_name = f"{obj.student.first_name} {obj.student.last_name}".strip()
        return full_name if full_name else obj.student.login_id


class GradebookStudentGradeItemSerializer(serializers.ModelSerializer):
    assessment_id = serializers.UUIDField(source="assessment.id", read_only=True)
    assessment_title = serializers.CharField(
        source="assessment.title",
        read_only=True,
    )
    assessment_type = serializers.CharField(
        source="assessment.assessment_type",
        read_only=True,
    )
    max_score = serializers.DecimalField(
        source="assessment.max_score",
        max_digits=7,
        decimal_places=2,
        read_only=True,
    )

    class Meta:
        model = GradeRecord
        fields = (
            "id",
            "assessment_id",
            "assessment_title",
            "assessment_type",
            "score",
            "max_score",
            "feedback",
            "graded_by",
            "updated_at",
        )
        read_only_fields = fields


class GradebookStudentFinalGradeSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinalGrade
        fields = (
            "id",
            "numeric_score",
            "letter_grade",
            "credits_awarded",
            "note",
            "awarded_by",
            "updated_at",
        )
        read_only_fields = fields


class CourseStudentGradebookSerializer(serializers.ModelSerializer):
    """
    Serializes a single student's enrollment row in
    `GET /api/v1/grading/courses/{course_id}/grades/` using prefetched relations.
    """

    enrollment_id = serializers.UUIDField(source="id", read_only=True)
    student_id = serializers.UUIDField(source="student.id", read_only=True)
    login_id = serializers.CharField(source="student.login_id", read_only=True)
    full_name = serializers.SerializerMethodField()
    enrollment_status = serializers.CharField(source="status", read_only=True)
    grades = serializers.SerializerMethodField()
    final_grade = serializers.SerializerMethodField()

    class Meta:
        model = CourseEnrollment
        fields = (
            "enrollment_id",
            "student_id",
            "login_id",
            "full_name",
            "enrollment_status",
            "is_active",
            "grades",
            "final_grade",
        )
        read_only_fields = fields

    def get_full_name(self, obj: CourseEnrollment) -> str:
        full_name = f"{obj.student.first_name} {obj.student.last_name}".strip()
        return full_name if full_name else obj.student.login_id

    def get_grades(self, obj: CourseEnrollment) -> list[dict]:
        records = list(obj.grade_records.all())
        return GradebookStudentGradeItemSerializer(records, many=True).data

    def get_final_grade(self, obj: CourseEnrollment) -> dict | None:
        try:
            fg = obj.final_grade
        except ObjectDoesNotExist:
            fg = None
        if fg is None:
            return None
        return GradebookStudentFinalGradeSerializer(fg).data


class StudentGradesFilterSerializer(serializers.Serializer):
    """
    Validates optional academic term filtering query parameters for
    `GET /api/v1/me/grades/`:
    Supports `academic_term`, `term`, `academic_term_id`, or `term_id`.
    """

    academic_term = serializers.PrimaryKeyRelatedField(
        queryset=AcademicTerm.objects.all(),
        required=False,
        allow_null=True,
        default=None,
    )

    def to_internal_value(self, data):
        if hasattr(data, "dict"):
            mutable = data.dict()
        elif isinstance(data, dict):
            mutable = dict(data)
        else:
            mutable = {}

        if "academic_term" not in mutable:
            for alias in ("term", "academic_term_id", "term_id"):
                if alias in mutable:
                    mutable["academic_term"] = mutable.pop(alias)
                    break
        return super().to_internal_value(mutable)


class StudentCourseGradesSerializer(serializers.ModelSerializer):
    """
    Read-only serializer for a student's own course grades and credits in
    `GET /api/v1/me/grades/`.
    """

    enrollment_id = serializers.UUIDField(source="id", read_only=True)
    enrollment_status = serializers.CharField(source="status", read_only=True)
    course_offering_id = serializers.UUIDField(
        source="course_offering.id",
        read_only=True,
    )
    course_offering_code = serializers.CharField(
        source="course_offering.code",
        read_only=True,
    )
    subject_code = serializers.CharField(
        source="course_offering.subject.code",
        read_only=True,
    )
    subject_name = serializers.CharField(
        source="course_offering.subject.name",
        read_only=True,
    )
    subject_credits = serializers.IntegerField(
        source="course_offering.subject.credits",
        read_only=True,
    )
    academic_term_id = serializers.UUIDField(
        source="course_offering.academic_term.id",
        read_only=True,
    )
    academic_term_name = serializers.CharField(
        source="course_offering.academic_term.name",
        read_only=True,
    )
    assessments = serializers.SerializerMethodField()
    final_grade = serializers.SerializerMethodField()

    class Meta:
        model = CourseEnrollment
        fields = (
            "enrollment_id",
            "enrollment_status",
            "is_active",
            "enrollment_date",
            "course_offering_id",
            "course_offering_code",
            "subject_code",
            "subject_name",
            "subject_credits",
            "academic_term_id",
            "academic_term_name",
            "assessments",
            "final_grade",
        )
        read_only_fields = fields

    def get_assessments(self, obj: CourseEnrollment) -> list[dict]:
        records = list(obj.grade_records.all())
        return GradebookStudentGradeItemSerializer(records, many=True).data

    def get_final_grade(self, obj: CourseEnrollment) -> dict | None:
        try:
            fg = obj.final_grade
        except ObjectDoesNotExist:
            fg = None
        if fg is None:
            return None
        return GradebookStudentFinalGradeSerializer(fg).data
