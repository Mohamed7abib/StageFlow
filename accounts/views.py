from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views import View

from .forms import (
    AccountDetailsForm,
    CompanyRegistrationForm,
    EmailAuthenticationForm,
    StudentRegistrationForm,
)
from .models import User


class RoleLoginView(LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True
    authentication_form = EmailAuthenticationForm

    def get_success_url(self):
        return reverse_lazy("core:dashboard")


class RoleLogoutView(LogoutView):
    next_page = reverse_lazy("core:home")


class StudentRegistrationView(View):
    template_name = "accounts/register_student.html"

    def get(self, request):
        if request.user.is_authenticated:
            return redirect("core:dashboard")
        return render(request, self.template_name, {"form": StudentRegistrationForm()})

    def post(self, request):
        if request.user.is_authenticated:
            return redirect("core:dashboard")
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Student account created successfully.")
            return redirect("students:profile_edit")
        return render(request, self.template_name, {"form": form})


class CompanyRegistrationView(View):
    template_name = "accounts/register_company.html"

    def get(self, request):
        if request.user.is_authenticated:
            return redirect("core:dashboard")
        return render(request, self.template_name, {"form": CompanyRegistrationForm()})

    def post(self, request):
        if request.user.is_authenticated:
            return redirect("core:dashboard")
        form = CompanyRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request,
                "Company account created. An administrator must verify it before publishing offers.",
            )
            return redirect("companies:profile_edit")
        return render(request, self.template_name, {"form": form})


class RoleRequiredMixin(LoginRequiredMixin, View):
    allowed_roles = ()

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return super().dispatch(request, *args, **kwargs)
        if request.user.role not in self.allowed_roles:
            raise Http404
        return super().dispatch(request, *args, **kwargs)


class AccountSettingsView(LoginRequiredMixin, View):
    template_name = "accounts/account_settings.html"

    def get(self, request):
        return render(request, self.template_name, {"form": AccountDetailsForm(instance=request.user)})

    def post(self, request):
        form = AccountDetailsForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Account details updated.")
            return redirect("accounts:account_settings")
        return render(request, self.template_name, {"form": form})
