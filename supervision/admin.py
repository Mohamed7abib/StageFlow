from django.contrib import admin

from .models import TeacherProfile


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "employee_number", "department", "specialization")
    list_filter = ("department",)
    search_fields = ("user__email", "employee_number", "specialization")
