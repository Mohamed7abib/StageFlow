from django.contrib import admin

from .models import StudentProfile


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "university", "department", "academic_year")
    list_filter = ("department", "academic_year")
    search_fields = ("user__email", "university", "specialization")
