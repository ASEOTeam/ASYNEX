from datetime import datetime, date, time, timedelta
import uuid
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.db.models.signals import m2m_changed
from django.dispatch import receiver


class Room(models.Model):
    """
    Represents a physical or virtual university classroom/laboratory
    with seating capacity.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    code = models.CharField(
        max_length=32,
        unique=True,
        db_index=True,
        verbose_name="Room Code",
        help_text="Unique room identifier (e.g., A-101, LAB-204).",
    )
    name = models.CharField(
        max_length=150,
        blank=True,
        default="",
        verbose_name="Room Name",
    )
    building = models.CharField(
        max_length=100,
        blank=True,
        default="",
        verbose_name="Building",
    )
    capacity = models.PositiveIntegerField(
        default=30,
        verbose_name="Capacity",
        help_text="Maximum student seating capacity (must be > 0).",
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        verbose_name="Active",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Created At",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Updated At",
    )

    class Meta:
        db_table = "timetable_rooms"
        verbose_name = "Room"
        verbose_name_plural = "Rooms"
        ordering = ["code"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(capacity__gt=0),
                name="timetable_room_capacity_positive",
            )
        ]

    def __str__(self) -> str:
        label = f" ({self.name})" if self.name else ""
        return f"{self.code}{label} [cap: {self.capacity}]"

    def clean(self) -> None:
        super().clean()
        if self.code:
            self.code = self.code.strip().upper()
        if self.name:
            self.name = self.name.strip()
        if self.building:
            self.building = self.building.strip()
        if not self.code:
            raise ValidationError({"code": "Room code cannot be blank."})
        if self.capacity is None or self.capacity <= 0:
            raise ValidationError(
                {"capacity": "Room capacity must be greater than zero."}
            )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class BellSchedule(models.Model):
    """
    Represents a configurable university bell schedule (e.g., Standard Schedule
    starting at 08:00 with 6 periods, or a special semester schedule).
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    name = models.CharField(
        max_length=150,
        unique=True,
        verbose_name="Schedule Name",
    )
    academic_term = models.ForeignKey(
        "academics.AcademicTerm",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="bell_schedules",
        verbose_name="Academic Term",
        help_text="Optional academic term this bell schedule is scoped to.",
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        verbose_name="Active",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Created At",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Updated At",
    )

    class Meta:
        db_table = "timetable_bell_schedules"
        verbose_name = "Bell Schedule"
        verbose_name_plural = "Bell Schedules"
        ordering = ["name"]

    def __str__(self) -> str:
        if self.academic_term_id:
            return f"{self.name} ({self.academic_term.name})"
        return self.name

    def clean(self) -> None:
        super().clean()
        if self.name:
            self.name = self.name.strip()
        if not self.name:
            raise ValidationError({"name": "Bell schedule name cannot be blank."})

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    @classmethod
    def create_default_schedule(
        cls,
        name: str = "Standard University Bell Schedule",
        academic_term=None,
        first_start_time: time = time(8, 0),
        lesson_duration_minutes: int = 80,
        break_duration_minutes: int = 10,
        period_count: int = 6,
    ) -> "BellSchedule":
        """
        Creates a configurable BellSchedule with `period_count` (defaults to 6)
        sequential periods starting at `first_start_time` (defaults to 08:00).
        Does not impose a permanent upper limit on the number of periods.
        """
        if period_count <= 0:
            raise ValidationError("period_count must be at least 1.")
        if lesson_duration_minutes <= 0:
            raise ValidationError("lesson_duration_minutes must be positive.")
        if break_duration_minutes < 0:
            raise ValidationError("break_duration_minutes cannot be negative.")

        with transaction.atomic():
            schedule = cls.objects.create(
                name=name,
                academic_term=academic_term,
                is_active=True,
            )
            current_dt = datetime.combine(date(2026, 1, 1), first_start_time)
            for period_num in range(1, period_count + 1):
                end_dt = current_dt + timedelta(minutes=lesson_duration_minutes)
                BellSchedulePeriod.objects.create(
                    bell_schedule=schedule,
                    period_number=period_num,
                    start_time=current_dt.time(),
                    end_time=end_dt.time(),
                )
                current_dt = end_dt + timedelta(minutes=break_duration_minutes)
        return schedule


class BellSchedulePeriod(models.Model):
    """
    Represents a single numbered lesson period within a `BellSchedule`
    (e.g., Period 1: 08:00 - 09:20).

    Rules enforced:
    - `period_number` >= 1 (supports 6 periods or more without a hardcoded ceiling).
    - `end_time` must be strictly after `start_time`.
    - `period_number` is unique per `bell_schedule`.
    - Periods within the same `bell_schedule` cannot overlap in time.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    bell_schedule = models.ForeignKey(
        BellSchedule,
        on_delete=models.CASCADE,
        related_name="periods",
        verbose_name="Bell Schedule",
    )
    period_number = models.PositiveSmallIntegerField(
        verbose_name="Period Number",
        help_text="Sequential lesson number starting from 1 (e.g., 1..6 or more).",
    )
    start_time = models.TimeField(
        verbose_name="Start Time",
    )
    end_time = models.TimeField(
        verbose_name="End Time",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Created At",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Updated At",
    )

    class Meta:
        db_table = "timetable_bell_schedule_periods"
        verbose_name = "Bell Schedule Period"
        verbose_name_plural = "Bell Schedule Periods"
        ordering = ["bell_schedule", "period_number"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(period_number__gte=1),
                name="timetable_period_number_gte_1",
            ),
            models.CheckConstraint(
                condition=models.Q(end_time__gt=models.F("start_time")),
                name="timetable_period_end_after_start",
            ),
            models.UniqueConstraint(
                fields=["bell_schedule", "period_number"],
                name="unique_period_number_per_bell_schedule",
            ),
        ]

    def __str__(self) -> str:
        return (
            f"{self.bell_schedule.name} — Period {self.period_number} "
            f"({self.start_time.strftime('%H:%M')}–{self.end_time.strftime('%H:%M')})"
        )

    def clean(self) -> None:
        super().clean()
        if self.period_number is None or self.period_number < 1:
            raise ValidationError(
                {"period_number": "Period number must be at least 1."}
            )
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            raise ValidationError(
                {"end_time": "Period end time must be strictly after start time."}
            )
        if self.bell_schedule_id and self.period_number:
            duplicate_num_qs = BellSchedulePeriod.objects.filter(
                bell_schedule_id=self.bell_schedule_id,
                period_number=self.period_number,
            ).exclude(pk=self.pk)
            if duplicate_num_qs.exists():
                raise ValidationError(
                    {
                        "period_number": (
                            "This period number already exists in the selected "
                            "bell schedule."
                        )
                    }
                )
        if self.bell_schedule_id and self.start_time and self.end_time:
            overlapping_qs = BellSchedulePeriod.objects.filter(
                bell_schedule_id=self.bell_schedule_id,
                start_time__lt=self.end_time,
                end_time__gt=self.start_time,
            ).exclude(pk=self.pk)
            if overlapping_qs.exists():
                raise ValidationError(
                    "This period overlaps in time with another period in the same bell schedule."
                )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class WeeklyLessonRule(models.Model):
    """
    Represents a recurring weekly lesson linked to a `CourseOffering`, a `Room`,
    a `weekday`, and a `BellSchedulePeriod` (with configurable start/end times).

    Supports multiple `AcademicGroup` cohorts and multiple assigned `teacher` users
    through `WeeklyLessonGroup` and `WeeklyLessonTeacher`.

    Conflict rules enforced for active lessons within the same `AcademicTerm` and `weekday`:
    - Room conflict: the same `Room` cannot be double-booked during overlapping times.
    - Group conflict: the same `AcademicGroup` cannot attend overlapping lessons.
    - Teacher conflict: the same `teacher` cannot teach overlapping lessons.
    """

    class Weekday(models.IntegerChoices):
        MONDAY = 1, "Monday"
        TUESDAY = 2, "Tuesday"
        WEDNESDAY = 3, "Wednesday"
        THURSDAY = 4, "Thursday"
        FRIDAY = 5, "Friday"
        SATURDAY = 6, "Saturday"
        SUNDAY = 7, "Sunday"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    course_offering = models.ForeignKey(
        "academics.CourseOffering",
        on_delete=models.CASCADE,
        related_name="weekly_lesson_rules",
        verbose_name="Course Offering",
    )
    room = models.ForeignKey(
        Room,
        on_delete=models.PROTECT,
        related_name="weekly_lesson_rules",
        verbose_name="Room",
    )
    period = models.ForeignKey(
        BellSchedulePeriod,
        on_delete=models.PROTECT,
        related_name="weekly_lesson_rules",
        verbose_name="Bell Schedule Period",
    )
    weekday = models.PositiveSmallIntegerField(
        choices=Weekday.choices,
        db_index=True,
        verbose_name="Weekday",
    )
    start_time = models.TimeField(
        blank=True,
        null=True,
        verbose_name="Start Time",
        help_text="Defaults to the selected period's start_time if omitted.",
    )
    end_time = models.TimeField(
        blank=True,
        null=True,
        verbose_name="End Time",
        help_text="Defaults to the selected period's end_time if omitted.",
    )
    groups = models.ManyToManyField(
        "academics.AcademicGroup",
        through="WeeklyLessonGroup",
        related_name="weekly_lesson_rules",
        verbose_name="Academic Groups",
    )
    teachers = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through="WeeklyLessonTeacher",
        related_name="weekly_lesson_rules",
        verbose_name="Teachers",
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        verbose_name="Active",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Created At",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Updated At",
    )

    class Meta:
        db_table = "timetable_weekly_lesson_rules"
        verbose_name = "Weekly Lesson Rule"
        verbose_name_plural = "Weekly Lesson Rules"
        ordering = ["weekday", "start_time", "room__code"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(weekday__gte=1, weekday__lte=7),
                name="timetable_weekly_lesson_valid_weekday",
            ),
            models.CheckConstraint(
                condition=models.Q(end_time__gt=models.F("start_time")),
                name="timetable_weekly_lesson_end_after_start",
            ),
        ]

    def __str__(self) -> str:
        day_label = self.get_weekday_display()
        start_str = self.start_time.strftime("%H:%M") if self.start_time else ""
        end_str = self.end_time.strftime("%H:%M") if self.end_time else ""
        return (
            f"{self.course_offering.code} | {day_label} {start_str}–{end_str} "
            f"| Room {self.room.code}"
        )

    def clean(self) -> None:
        super().clean()

        # Sync start_time and end_time from BellSchedulePeriod if not explicitly provided
        if self.period_id:
            if self.start_time is None:
                self.start_time = self.period.start_time
            if self.end_time is None:
                self.end_time = self.period.end_time

        if self.weekday is None or not (1 <= int(self.weekday) <= 7):
            raise ValidationError(
                {"weekday": "Weekday must be between 1 (Monday) and 7 (Sunday)."}
            )

        if not self.start_time or not self.end_time:
            raise ValidationError(
                "Both start_time and end_time are required for a weekly lesson rule."
            )

        if self.end_time <= self.start_time:
            raise ValidationError(
                {"end_time": "Lesson end time must be strictly after start time."}
            )

        # Validate academic term consistency between BellSchedule (if term-scoped) and CourseOffering
        if self.course_offering_id and self.period_id:
            bell_term_id = self.period.bell_schedule.academic_term_id
            if (
                bell_term_id is not None
                and bell_term_id != self.course_offering.academic_term_id
            ):
                raise ValidationError(
                    {
                        "period": (
                            "The selected bell schedule belongs to a different "
                            "academic term than the course offering."
                        )
                    }
                )

        if self.is_active and self.room_id and not self.room.is_active:
            raise ValidationError(
                {"room": "Cannot schedule an active lesson in an inactive room."}
            )

        if self.is_active and self.course_offering_id and not self.course_offering.is_active:
            raise ValidationError(
                {
                    "course_offering": (
                        "Cannot schedule an active lesson for an inactive course offering."
                    )
                }
            )

        # Conflict checks for active lessons in the same academic term & weekday
        if (
            self.is_active
            and self.course_offering_id
            and self.room_id
            and self.weekday
            and self.start_time
            and self.end_time
        ):
            term_id = self.course_offering.academic_term_id

            overlapping_lessons_in_term = WeeklyLessonRule.objects.filter(
                is_active=True,
                course_offering__academic_term_id=term_id,
                weekday=self.weekday,
                start_time__lt=self.end_time,
                end_time__gt=self.start_time,
            ).exclude(pk=self.pk)

            # 1. Room conflict check
            room_conflict = overlapping_lessons_in_term.filter(
                room_id=self.room_id
            ).first()
            if room_conflict:
                raise ValidationError(
                    {
                        "room": (
                            f"Room '{self.room.code}' is already booked for "
                            f"'{room_conflict.course_offering.code}' during an "
                            f"overlapping time on {self.get_weekday_display()}."
                        )
                    }
                )

            # 2. If updating an existing lesson rule, check conflicts for already attached groups & teachers
            if self.pk and WeeklyLessonRule.objects.filter(pk=self.pk).exists():
                attached_group_ids = list(
                    self.lesson_groups.values_list("academic_group_id", flat=True)
                )
                if attached_group_ids:
                    group_conflict = overlapping_lessons_in_term.filter(
                        lesson_groups__academic_group_id__in=attached_group_ids
                    ).first()
                    if group_conflict:
                        raise ValidationError(
                            "Updating this lesson's time/weekday causes a schedule conflict "
                            "for one or more assigned academic groups."
                        )

                attached_teacher_ids = list(
                    self.lesson_teachers.values_list("teacher_id", flat=True)
                )
                if attached_teacher_ids:
                    teacher_conflict = overlapping_lessons_in_term.filter(
                        lesson_teachers__teacher_id__in=attached_teacher_ids
                    ).first()
                    if teacher_conflict:
                        raise ValidationError(
                            "Updating this lesson's time/weekday causes a schedule conflict "
                            "for one or more assigned teachers."
                        )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class WeeklyLessonGroup(models.Model):
    """
    Assigns an `AcademicGroup` to a `WeeklyLessonRule`.
    Supports multiple groups attending the same lesson while preventing
    term mismatches, duplicates, and overlapping group schedules.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    lesson_rule = models.ForeignKey(
        WeeklyLessonRule,
        on_delete=models.CASCADE,
        related_name="lesson_groups",
        verbose_name="Weekly Lesson Rule",
    )
    academic_group = models.ForeignKey(
        "academics.AcademicGroup",
        on_delete=models.CASCADE,
        related_name="weekly_lesson_links",
        verbose_name="Academic Group",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Created At",
    )

    class Meta:
        db_table = "timetable_weekly_lesson_groups"
        verbose_name = "Weekly Lesson Group"
        verbose_name_plural = "Weekly Lesson Groups"
        ordering = ["lesson_rule", "academic_group"]
        constraints = [
            models.UniqueConstraint(
                fields=["lesson_rule", "academic_group"],
                name="unique_group_per_weekly_lesson",
            )
        ]

    def __str__(self) -> str:
        return f"{self.academic_group.code} -> {self.lesson_rule}"

    def clean(self) -> None:
        super().clean()
        if not self.lesson_rule_id or not self.academic_group_id:
            return

        lesson = self.lesson_rule
        group = self.academic_group

        # 1. Academic term match check
        if lesson.course_offering.academic_term_id != group.academic_term_id:
            raise ValidationError(
                {
                    "academic_group": (
                        "The academic group's term must match the lesson's "
                        "course offering academic term."
                    )
                }
            )

        if not group.is_active:
            raise ValidationError(
                {
                    "academic_group": (
                        "Cannot assign an inactive academic group to a lesson."
                    )
                }
            )

        # 2. Duplicate check within the same lesson
        duplicate_qs = WeeklyLessonGroup.objects.filter(
            lesson_rule_id=lesson.id,
            academic_group_id=group.id,
        ).exclude(pk=self.pk)
        if duplicate_qs.exists():
            raise ValidationError(
                "This academic group is already assigned to this lesson."
            )

        # 3. Overlapping lesson conflict check for the same group in the same term and weekday
        if lesson.is_active:
            conflicting_lesson = (
                WeeklyLessonRule.objects.filter(
                    is_active=True,
                    course_offering__academic_term_id=group.academic_term_id,
                    weekday=lesson.weekday,
                    start_time__lt=lesson.end_time,
                    end_time__gt=lesson.start_time,
                    lesson_groups__academic_group_id=group.id,
                )
                .exclude(pk=lesson.id)
                .first()
            )
            if conflicting_lesson:
                raise ValidationError(
                    {
                        "academic_group": (
                            f"Academic group '{group.code}' already has an overlapping "
                            f"lesson ('{conflicting_lesson.course_offering.code}') on "
                            f"{lesson.get_weekday_display()}."
                        )
                    }
                )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class WeeklyLessonTeacher(models.Model):
    """
    Assigns a teacher (`accounts.User` with `user_type == 'teacher'`) to a `WeeklyLessonRule`.
    Supports multiple teachers in one lesson while preventing non-teacher accounts,
    duplicates, and overlapping teacher schedules.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="ID",
    )
    lesson_rule = models.ForeignKey(
        WeeklyLessonRule,
        on_delete=models.CASCADE,
        related_name="lesson_teachers",
        verbose_name="Weekly Lesson Rule",
    )
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="weekly_lesson_links",
        verbose_name="Teacher",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Created At",
    )

    class Meta:
        db_table = "timetable_weekly_lesson_teachers"
        verbose_name = "Weekly Lesson Teacher"
        verbose_name_plural = "Weekly Lesson Teachers"
        ordering = ["lesson_rule", "teacher"]
        constraints = [
            models.UniqueConstraint(
                fields=["lesson_rule", "teacher"],
                name="unique_teacher_per_weekly_lesson",
            )
        ]

    def __str__(self) -> str:
        return f"{self.teacher.login_id} -> {self.lesson_rule}"

    def clean(self) -> None:
        super().clean()
        if not self.lesson_rule_id or not self.teacher_id:
            return

        lesson = self.lesson_rule
        teacher = self.teacher

        # 1. Teacher eligibility check
        if not teacher.is_teacher:
            raise ValidationError(
                {
                    "teacher": (
                        "Only users with 'teacher' account type can be assigned "
                        "to teach a lesson."
                    )
                }
            )
        if not teacher.is_active:
            raise ValidationError(
                {"teacher": "Inactive teacher accounts cannot be assigned to a lesson."}
            )

        # 2. Duplicate check within the same lesson
        duplicate_qs = WeeklyLessonTeacher.objects.filter(
            lesson_rule_id=lesson.id,
            teacher_id=teacher.id,
        ).exclude(pk=self.pk)
        if duplicate_qs.exists():
            raise ValidationError(
                "This teacher is already assigned to this lesson."
            )

        # 3. Overlapping lesson conflict check for the same teacher in the same term and weekday
        if lesson.is_active:
            term_id = lesson.course_offering.academic_term_id
            conflicting_lesson = (
                WeeklyLessonRule.objects.filter(
                    is_active=True,
                    course_offering__academic_term_id=term_id,
                    weekday=lesson.weekday,
                    start_time__lt=lesson.end_time,
                    end_time__gt=lesson.start_time,
                    lesson_teachers__teacher_id=teacher.id,
                )
                .exclude(pk=lesson.id)
                .first()
            )
            if conflicting_lesson:
                raise ValidationError(
                    {
                        "teacher": (
                            f"Teacher '{teacher.login_id}' is already scheduled to teach "
                            f"an overlapping lesson ('{conflicting_lesson.course_offering.code}') "
                            f"on {lesson.get_weekday_display()}."
                        )
                    }
                )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


@receiver(m2m_changed, sender=WeeklyLessonGroup)
def validate_weekly_lesson_groups_m2m(sender, instance, action, reverse, model, pk_set, **kwargs):
    """
    Ensures `lesson_rule.groups.add(...)` also executes `WeeklyLessonGroup.clean()`
    validation (term matching, duplicates, and group time-overlap conflict checks).
    """
    if action != "pre_add" or not pk_set:
        return
    if not reverse:
        for group_id in pk_set:
            link = WeeklyLessonGroup(
                lesson_rule=instance,
                academic_group_id=group_id,
            )
            link.clean()
    else:
        for lesson_id in pk_set:
            link = WeeklyLessonGroup(
                lesson_rule_id=lesson_id,
                academic_group=instance,
            )
            link.clean()


@receiver(m2m_changed, sender=WeeklyLessonTeacher)
def validate_weekly_lesson_teachers_m2m(sender, instance, action, reverse, model, pk_set, **kwargs):
    """
    Ensures `lesson_rule.teachers.add(...)` also executes `WeeklyLessonTeacher.clean()`
    validation (teacher eligibility, duplicates, and teacher time-overlap conflict checks).
    """
    if action != "pre_add" or not pk_set:
        return
    if not reverse:
        for teacher_id in pk_set:
            link = WeeklyLessonTeacher(
                lesson_rule=instance,
                teacher_id=teacher_id,
            )
            link.clean()
    else:
        for lesson_id in pk_set:
            link = WeeklyLessonTeacher(
                lesson_rule_id=lesson_id,
                teacher=instance,
            )
            link.clean()
