from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import redirect, render

from accounts.views import RoleRequiredMixin


def home(request):
    if request.user.is_authenticated:
        return redirect("core:dashboard")
    return render(request, "core/home.html")


@login_required
def dashboard(request):
    role_routes = {
        "student": "core:student_dashboard",
        "company": "core:company_dashboard",
        "teacher": "core:teacher_dashboard",
        "admin": "core:admin_dashboard",
    }
    return redirect(role_routes.get(request.user.role, "core:home"))


class StudentDashboardView(RoleRequiredMixin):
    allowed_roles = ("student",)

    def get(self, request):
        return render(request, "core/student_dashboard.html")


class CompanyDashboardView(RoleRequiredMixin):
    allowed_roles = ("company",)

    def get(self, request):
        profile = getattr(request.user, "company_profile", None)
        return render(
            request,
            "core/company_dashboard.html",
            {"profile": profile},
        )


class TeacherDashboardView(RoleRequiredMixin):
    allowed_roles = ("teacher",)

    def get(self, request):
        profile = getattr(request.user, "teacher_profile", None)
        return render(
            request,
            "core/teacher_dashboard.html",
            {"profile": profile},
        )


class AdminDashboardView(RoleRequiredMixin):
    allowed_roles = ("admin",)

    def get(self, request):
        return render(request, "core/admin_dashboard.html")
