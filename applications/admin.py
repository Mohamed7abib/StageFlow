from django.contrib import admin

from .models import ApplicationDocument, InternshipApplication


class ApplicationDocumentInline(admin.TabularInline):
    model = ApplicationDocument
    extra = 0
    readonly_fields = ("uploaded_at",)


@admin.register(InternshipApplication)
class InternshipApplicationAdmin(admin.ModelAdmin):
    list_display = ("student", "offer", "status", "submitted_at")
    list_filter = ("status", "submitted_at")
    search_fields = ("student__user__email", "offer__title", "offer__company__name")
    inlines = (ApplicationDocumentInline,)


@admin.register(ApplicationDocument)
class ApplicationDocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "application", "uploaded_at")
    search_fields = ("title", "application__student__user__email")
    readonly_fields = ("uploaded_at",)
