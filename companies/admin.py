from django.contrib import admin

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
