from django.contrib import admin
from django.contrib import messages
from django.utils import timezone

from companies.models import CompanyProfile
from .models import Department, InternshipOffer


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "updated_at")
    search_fields = ("name", "code")


@admin.register(InternshipOffer)
class InternshipOfferAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "company",
        "domain",
        "location",
        "application_deadline",
        "is_active",
    )
    list_filter = ("is_active", "internship_type", "domain", "application_deadline")
    search_fields = ("title", "company__name", "domain", "location")
    actions = ("publish_verified_offers", "deactivate_offers")

    @admin.action(description="Publish selected offers from verified companies")
    def publish_verified_offers(self, request, queryset):
        updated = queryset.filter(
            company__verification_status=CompanyProfile.VerificationStatus.VERIFIED,
        ).update(is_active=True, updated_at=timezone.now())
        self.message_user(
            request,
            f"{updated} offer(s) published.",
            messages.SUCCESS,
        )

    @admin.action(description="Deactivate selected offers")
    def deactivate_offers(self, request, queryset):
        updated = queryset.update(is_active=False, updated_at=timezone.now())
        self.message_user(
            request,
            f"{updated} offer(s) deactivated.",
            messages.WARNING,
        )
