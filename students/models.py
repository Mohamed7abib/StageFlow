import os

from django.core.exceptions import ValidationError
from django.db import models

from accounts.models import User
from internships.models import Department


def validate_pdf_upload(file, label):
    if os.path.splitext(file.name)[1].lower() != ".pdf":
        raise ValidationError(f"The {label} must be a PDF file.")
    if getattr(file, "size", 0) > 5 * 1024 * 1024:
        raise ValidationError(f"The {label} cannot exceed 5 MB.")
    content_type = getattr(file, "content_type", None)
    if content_type and content_type not in {"application/pdf", "application/x-pdf"}:
        raise ValidationError(f"The {label} must use the PDF file type.")
    if hasattr(file, "seek"):
        file.seek(0)
        signature = file.read(5)
        file.seek(0)
        if signature != b"%PDF-":
            raise ValidationError(f"The uploaded {label} is not a valid PDF file.")


def validate_pdf(file):
    validate_pdf_upload(file, "CV")


class StudentProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="student_profile",
    )
    university = models.CharField(max_length=150)
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name="student_profiles",
        null=True,
        blank=True,
    )
    specialization = models.CharField(max_length=150)
    academic_year = models.CharField(max_length=50)
    skills = models.TextField(blank=True)
    professional_summary = models.TextField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    cv = models.FileField(
        upload_to="student_cvs/",
        blank=True,
        null=True,
        validators=[validate_pdf],
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.email} - Student Profile"
