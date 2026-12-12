from django.db import models

from accounts.models import User
from internships.models import Department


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
