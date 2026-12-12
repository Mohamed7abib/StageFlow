from django.contrib import admin
from django.contrib import messages
from django.utils import timezone

from .models import CompanyProfile


@admin.register(CompanyProfile)
class CompanyProfileAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "user",
        "industry",
        "location",
        "verification_status",
        "updated_at",
    )
    list_filter = ("verification_status", "industry")
    search_fields = ("name", "user__email", "industry")
    actions = ("verify_companies", "reject_companies")

    @admin.action(description="Verify selected companies")
    def verify_companies(self, request, queryset):
        updated = queryset.update(
            verification_status=CompanyProfile.VerificationStatus.VERIFIED,
            updated_at=timezone.now(),
        )
        self.message_user(
            request,
            f"{updated} company profile(s) verified.",
            messages.SUCCESS,
        )

    @admin.action(description="Reject selected companies")
    def reject_companies(self, request, queryset):
        updated = queryset.update(
            verification_status=CompanyProfile.VerificationStatus.REJECTED,
            updated_at=timezone.now(),
        )
        self.message_user(
            request,
            f"{updated} company profile(s) rejected.",
            messages.WARNING,
        )
