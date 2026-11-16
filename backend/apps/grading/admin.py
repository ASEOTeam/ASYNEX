from django.contrib import admin
from apps.grading.models import Assessment, FinalGrade, GradeRecord


class GradeRecordInline(admin.TabularInline):
    model = GradeRecord
    extra = 0
    autocomplete_fields = ["enrollment", "student", "graded_by"]
    readonly_fields = ["created_at", "updated_at"]


@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = [
        "title",
        "course_offering",
        "assessment_type",
        "max_score",
        "due_date",
        "is_active",
        "created_by",
        "created_at",
    ]
    list_filter = [
        "assessment_type",
        "is_active",
        "course_offering__academic_term",
        "course_offering__subject",
    ]
    search_fields = [
        "title",
        "course_offering__code",
        "course_offering__subject__code",
        "course_offering__subject__name",
    ]
    autocomplete_fields = ["course_offering", "created_by"]
    readonly_fields = ["id", "created_at", "updated_at"]
    inlines = [GradeRecordInline]


@admin.register(GradeRecord)
class GradeRecordAdmin(admin.ModelAdmin):
    list_display = [
        "student",
        "assessment",
        "score",
        "graded_by",
        "updated_at",
    ]
    list_filter = [
        "assessment__assessment_type",
        "assessment__course_offering__academic_term",
        "assessment__course_offering__subject",
    ]
    search_fields = [
        "student__login_id",
        "student__first_name",
        "student__last_name",
        "assessment__title",
        "assessment__course_offering__code",
        "feedback",
    ]
    autocomplete_fields = ["assessment", "enrollment", "student", "graded_by"]
    readonly_fields = ["id", "created_at", "updated_at"]


@admin.register(FinalGrade)
class FinalGradeAdmin(admin.ModelAdmin):
    list_display = [
        "student",
        "course_offering",
        "numeric_score",
        "letter_grade",
        "credits_awarded",
        "awarded_by",
        "updated_at",
    ]
    list_filter = [
        "course_offering__academic_term",
        "course_offering__subject",
        "letter_grade",
    ]
    search_fields = [
        "student__login_id",
        "student__first_name",
        "student__last_name",
        "course_offering__code",
        "course_offering__subject__code",
        "letter_grade",
        "note",
    ]
    autocomplete_fields = ["course_offering", "enrollment", "student", "awarded_by"]
    readonly_fields = ["id", "created_at", "updated_at"]
