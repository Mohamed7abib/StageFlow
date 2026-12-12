from django.contrib import messages
from django.shortcuts import redirect, render

from accounts.views import RoleRequiredMixin
from .forms import StudentProfileForm
from .models import StudentProfile


class StudentProfileView(RoleRequiredMixin):
    allowed_roles = ("student",)

    def get(self, request):
        profile, _ = StudentProfile.objects.get_or_create(
            user=request.user,
            defaults={
                "university": "",
                "specialization": "",
                "academic_year": "",
            },
        )
        return render(
            request,
            "students/profile_form.html",
            {"form": StudentProfileForm(instance=profile)},
        )

    def post(self, request):
        profile, _ = StudentProfile.objects.get_or_create(
            user=request.user,
            defaults={
                "university": "",
                "specialization": "",
                "academic_year": "",
            },
        )
        form = StudentProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Student profile saved.")
            return redirect("students:profile_edit")
        return render(request, "students/profile_form.html", {"form": form})
