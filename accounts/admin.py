from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib import messages

from .models import User
from supervision.models import TeacherProfile


class TeacherProfileInline(admin.StackedInline):
    model = TeacherProfile
    extra = 0
    max_num = 1
    can_delete = False


@admin.register(User)
class StageFlowUserAdmin(UserAdmin):
    ordering = ("email",)
    list_display = ("email", "role", "is_active", "is_staff", "created_at")
    list_filter = ("role", "is_active", "is_staff")
    search_fields = ("email", "first_name", "last_name")
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Role", {"fields": ("role",)}),
        ("Personal info", {"fields": ("first_name", "last_name")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "password1", "password2", "role", "is_active"),
        }),
    )

    actions = ("activate_users", "deactivate_users")
    inlines = (TeacherProfileInline,)

    @admin.action(description="Activate selected accounts")
    def activate_users(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f"{updated} account(s) activated.", messages.SUCCESS)

    @admin.action(description="Deactivate selected accounts")
    def deactivate_users(self, request, queryset):
        updated = queryset.exclude(pk=request.user.pk).update(is_active=False)
        self.message_user(
            request,
            f"{updated} account(s) deactivated.",
            messages.WARNING,
        )
