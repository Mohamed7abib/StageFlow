from django.contrib import messages
from django.shortcuts import redirect, render

from accounts.views import RoleRequiredMixin
from .forms import CompanyProfileForm
from .models import CompanyProfile


class CompanyProfileView(RoleRequiredMixin):
    allowed_roles = ("company",)

    def get(self, request):
        profile, _ = CompanyProfile.objects.get_or_create(
            user=request.user,
            defaults={
                "name": "",
                "industry": "",
                "location": "",
            },
        )
        return render(
            request,
            "companies/profile_form.html",
            {"form": CompanyProfileForm(instance=profile), "profile": profile},
        )

    def post(self, request):
        profile, _ = CompanyProfile.objects.get_or_create(
            user=request.user,
            defaults={
                "name": "",
                "industry": "",
                "location": "",
            },
        )
        form = CompanyProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Company profile saved.")
            return redirect("companies:profile_edit")
        return render(
            request,
            "companies/profile_form.html",
            {"form": form, "profile": profile},
        )
