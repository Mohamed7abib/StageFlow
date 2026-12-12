from django.urls import path

from .views import (
    AdminDashboardView,
    CompanyDashboardView,
    StudentDashboardView,
    TeacherDashboardView,
    dashboard,
    home,
)

app_name = "core"

urlpatterns = [
    path("", home, name="home"),
    path("dashboard/", dashboard, name="dashboard"),
    path("dashboard/student/", StudentDashboardView.as_view(), name="student_dashboard"),
    path("dashboard/company/", CompanyDashboardView.as_view(), name="company_dashboard"),
    path("dashboard/teacher/", TeacherDashboardView.as_view(), name="teacher_dashboard"),
    path("dashboard/admin/", AdminDashboardView.as_view(), name="admin_dashboard"),
]
