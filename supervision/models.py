from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator

from applications.models import InternshipApplication
from accounts.models import User
from internships.models import Department
from students.models import validate_pdf_upload


def validate_report_pdf(file):
    validate_pdf_upload(file, "report")


class TeacherProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="teacher_profile",
    )
    employee_number = models.CharField(max_length=50, unique=True)
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name="teacher_profiles",
        null=True,
        blank=True,
    )
    specialization = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    office = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.email} - {self.employee_number}"


class Internship(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        ON_HOLD = "on_hold", "On hold"
        COMPLETED = "completed", "Completed"

    application = models.OneToOneField(
        InternshipApplication,
        on_delete=models.PROTECT,
        related_name="internship",
    )
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        db_index=True,
    )
    progress = models.PositiveSmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def student(self):
        return self.application.student

    @property
    def offer(self):
        return self.application.offer

    def __str__(self):
        return f"{self.application.student.user.email} — {self.application.offer.title}"


class SupervisionAssignment(models.Model):
    internship = models.ForeignKey(
        Internship,
        on_delete=models.CASCADE,
        related_name="supervision_assignments",
    )
    teacher = models.ForeignKey(
        TeacherProfile,
        on_delete=models.PROTECT,
        related_name="supervision_assignments",
    )
    assigned_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True, db_index=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ("assigned_at",)
        constraints = [
            models.UniqueConstraint(
                fields=("internship", "teacher"),
                name="unique_internship_teacher_assignment",
            ),
        ]

    def __str__(self):
        return f"{self.teacher} supervises {self.internship}"


class InternshipReport(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Awaiting review"
        APPROVED = "approved", "Approved"
        REVISION = "revision", "Corrections requested"

    internship = models.ForeignKey(
        Internship,
        on_delete=models.CASCADE,
        related_name="reports",
    )
    title = models.CharField(max_length=180)
    summary = models.TextField(blank=True)
    file = models.FileField(
        upload_to="internship_reports/",
        validators=[validate_report_pdf],
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    feedback = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(
        TeacherProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_reports",
    )
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ("-submitted_at",)

    def __str__(self):
        return f"{self.title} — {self.internship}"


class Evaluation(models.Model):
    internship = models.ForeignKey(
        Internship,
        on_delete=models.CASCADE,
        related_name="evaluations",
    )
    evaluator = models.ForeignKey(
        TeacherProfile,
        on_delete=models.PROTECT,
        related_name="evaluations",
    )
    score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    strengths = models.TextField()
    improvements = models.TextField(blank=True)
    comments = models.TextField(blank=True)
    completed_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-completed_at",)
        constraints = [
            models.UniqueConstraint(
                fields=("internship", "evaluator"),
                name="unique_internship_teacher_evaluation",
            ),
        ]

    def __str__(self):
        return f"Evaluation for {self.internship}"
