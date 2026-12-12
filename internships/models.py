from django.db import models

from companies.models import CompanyProfile


class Department(models.Model):
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=30, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("name",)

    def __str__(self):
        return f"{self.name} ({self.code})"


class InternshipOffer(models.Model):
    class InternshipType(models.TextChoices):
        INTERNSHIP = "internship", "Internship"
        FINAL_YEAR_PROJECT = "pfe", "Final-year project"
        SUMMER = "summer", "Summer internship"

    company = models.ForeignKey(
        CompanyProfile,
        on_delete=models.PROTECT,
        related_name="internship_offers",
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        related_name="internship_offers",
        null=True,
        blank=True,
    )
    title = models.CharField(max_length=180)
    description = models.TextField()
    requirements = models.TextField(blank=True)
    domain = models.CharField(max_length=120, db_index=True)
    location = models.CharField(max_length=150, db_index=True)
    internship_type = models.CharField(
        max_length=20,
        choices=InternshipType.choices,
        default=InternshipType.INTERNSHIP,
    )
    application_deadline = models.DateField(db_index=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    available_positions = models.PositiveSmallIntegerField(default=1)
    is_active = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("application_deadline", "-created_at")
        indexes = [
            models.Index(
                fields=("is_active", "application_deadline"),
                name="offer_active_deadline_idx",
            ),
        ]

    def __str__(self):
        return self.title
