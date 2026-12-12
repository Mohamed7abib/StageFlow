from django.db import models

from internships.models import InternshipOffer
from students.models import StudentProfile
from students.models import validate_pdf


class InternshipApplication(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        UNDER_REVIEW = "under_review", "Under Review"
        ACCEPTED = "accepted", "Accepted"
        REJECTED = "rejected", "Rejected"
        WITHDRAWN = "withdrawn", "Withdrawn"

    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name="applications",
    )
    offer = models.ForeignKey(
        InternshipOffer,
        on_delete=models.PROTECT,
        related_name="applications",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    cover_message = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-submitted_at",)
        constraints = [
            models.UniqueConstraint(
                fields=("student", "offer"),
                name="unique_student_offer_application",
            ),
        ]
        indexes = [
            models.Index(fields=("student", "status"), name="application_student_status_idx"),
        ]

    def __str__(self):
        return f"{self.student.user.email} — {self.offer.title}"


class ApplicationDocument(models.Model):
    application = models.ForeignKey(
        InternshipApplication,
        on_delete=models.CASCADE,
        related_name="documents",
    )
    title = models.CharField(max_length=180)
    file = models.FileField(
        upload_to="application_documents/",
        validators=[validate_pdf],
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
