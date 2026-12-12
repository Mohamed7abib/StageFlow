from django.contrib import messages
from django.shortcuts import redirect, render

from accounts.views import RoleRequiredMixin
from .forms import TeacherProfileForm
from .models import TeacherProfile


class TeacherProfileView(RoleRequiredMixin):
    allowed_roles = ("teacher",)

    def get(self, request):
        profile = getattr(request.user, "teacher_profile", None)
        if profile is None:
            profile = TeacherProfile.objects.create(
                user=request.user,
                employee_number=f"T-{request.user.pk}",
            )
        return render(
            request,
            "supervision/profile_form.html",
            {"form": TeacherProfileForm(instance=profile)},
        )

    def post(self, request):
        profile = getattr(request.user, "teacher_profile", None)
        if profile is None:
            profile = TeacherProfile.objects.create(
                user=request.user,
                employee_number=f"T-{request.user.pk}",
            )
        form = TeacherProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Teacher profile saved.")
            return redirect("supervision:profile_edit")
        return render(request, "supervision/profile_form.html", {"form": form})
