from django.contrib import admin

from .models import Evaluation, Internship, InternshipReport, SupervisionAssignment, TeacherProfile


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "employee_number", "department", "specialization")
    list_filter = ("department",)
    search_fields = ("user__email", "employee_number", "specialization")


@admin.register(Internship)
class InternshipAdmin(admin.ModelAdmin):
    list_display = ("application", "status", "progress", "start_date", "end_date")
    list_filter = ("status",)
    search_fields = ("application__student__user__email", "application__offer__title")


@admin.register(SupervisionAssignment)
class SupervisionAssignmentAdmin(admin.ModelAdmin):
    list_display = ("internship", "teacher", "is_active", "assigned_at")
    list_filter = ("is_active", "teacher__department")
    search_fields = ("teacher__user__email", "internship__application__student__user__email")


@admin.register(InternshipReport)
class InternshipReportAdmin(admin.ModelAdmin):
    list_display = ("title", "internship", "status", "submitted_at", "reviewed_by")
    list_filter = ("status", "submitted_at")
    search_fields = ("title", "internship__application__student__user__email")
    readonly_fields = ("submitted_at", "reviewed_at")


@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display = ("internship", "evaluator", "score", "completed_at")
    list_filter = ("completed_at",)
    search_fields = ("internship__application__student__user__email", "evaluator__user__email")
    readonly_fields = ("completed_at",)
