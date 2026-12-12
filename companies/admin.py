from django.contrib import admin
from django.contrib import messages
from django.db import transaction
from django.utils import timezone

from notifications.services import create_notification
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
        updated = self._update_verification(
            queryset,
            CompanyProfile.VerificationStatus.VERIFIED,
            "Company verification approved",
            "Your company account has been verified. You can now publish internship offers.",
        )
        self.message_user(
            request,
            f"{updated} company profile(s) verified.",
            messages.SUCCESS,
        )

    @admin.action(description="Reject selected companies")
    def reject_companies(self, request, queryset):
        updated = self._update_verification(
            queryset,
            CompanyProfile.VerificationStatus.REJECTED,
            "Company verification declined",
            "Your company verification request was declined. Contact an administrator for more information.",
        )
        self.message_user(
            request,
            f"{updated} company profile(s) rejected.",
            messages.WARNING,
        )

    @transaction.atomic
    def _update_verification(self, queryset, status, title, message):
        updated = 0
        for company in queryset.select_related("user"):
            if company.verification_status == status:
                continue
            company.verification_status = status
            company.updated_at = timezone.now()
            company.save(update_fields=("verification_status", "updated_at"))
            create_notification(
                recipient=company.user,
                title=title,
                message=message,
                related_object=company,
            )
            updated += 1
        return updated
