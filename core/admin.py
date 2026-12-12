from django.contrib import admin

from .models import ActivityLog


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "actor", "action", "ip_address")
    list_filter = ("action", "created_at")
    search_fields = ("actor__email", "action", "description", "ip_address")
    readonly_fields = (
        "actor",
        "action",
        "description",
        "ip_address",
        "user_agent",
        "created_at",
    )
    ordering = ("-created_at", "-pk")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
