from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied, ValidationError

from .models import ApplicationDocument, InternshipApplication
from .services import transition_application


class ApplicationDocumentInline(admin.TabularInline):
    model = ApplicationDocument
    extra = 0
    readonly_fields = ("title", "file", "uploaded_at")
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(InternshipApplication)
class InternshipApplicationAdmin(admin.ModelAdmin):
    list_display = ("student", "offer", "status", "submitted_at")
    list_filter = ("status", "submitted_at")
    search_fields = ("student__user__email", "offer__title", "offer__company__name")
    inlines = (ApplicationDocumentInline,)
    readonly_fields = ("student", "offer", "status", "cover_message", "submitted_at", "updated_at")
    actions = ("accept_selected", "reject_selected")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def _transition_selected(self, request, queryset, status):
        updated_count = 0
        failures = []
        for application in queryset:
            try:
                transition_application(
                    application_id=application.pk,
                    actor=request.user,
                    new_status=status,
                )
            except (PermissionDenied, ValidationError) as error:
                failures.append(f"Application #{application.pk}: {error}")
            else:
                updated_count += 1
        if updated_count:
            self.message_user(
                request,
                f"{updated_count} application(s) {status}.",
                messages.SUCCESS,
            )
        for failure in failures[:5]:
            self.message_user(request, failure, messages.WARNING)
        if len(failures) > 5:
            self.message_user(
                request,
                f"{len(failures) - 5} additional application(s) could not be updated.",
                messages.WARNING,
            )

    @admin.action(description="Accept selected applications")
    def accept_selected(self, request, queryset):
        self._transition_selected(
            request,
            queryset,
            InternshipApplication.Status.ACCEPTED,
        )

    @admin.action(description="Reject selected applications")
    def reject_selected(self, request, queryset):
        self._transition_selected(
            request,
            queryset,
            InternshipApplication.Status.REJECTED,
        )


@admin.register(ApplicationDocument)
class ApplicationDocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "application", "uploaded_at")
    search_fields = ("title", "application__student__user__email")
    readonly_fields = ("application", "title", "file", "uploaded_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
