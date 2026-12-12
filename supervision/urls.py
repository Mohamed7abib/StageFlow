from django.urls import path

from .views import (
    InternshipReportDownloadView,
    StudentInternshipListView,
    StudentReportCreateView,
    TeacherAssignedStudentsView,
    TeacherEvaluationView,
    TeacherProfileView,
    TeacherReportReviewView,
    TeacherStudentDetailView,
)

app_name = "supervision"

urlpatterns = [
    path("profile/", TeacherProfileView.as_view(), name="profile_edit"),
    path("student/internships/", StudentInternshipListView.as_view(), name="student_internships"),
    path(
        "student/internships/<int:pk>/reports/new/",
        StudentReportCreateView.as_view(),
        name="report_create",
    ),
    path(
        "reports/<int:pk>/download/",
        InternshipReportDownloadView.as_view(),
        name="report_download",
    ),
    path("students/", TeacherAssignedStudentsView.as_view(), name="assigned_students"),
    path(
        "students/<int:student_pk>/",
        TeacherStudentDetailView.as_view(),
        name="student_detail",
    ),
    path(
        "reports/<int:pk>/review/",
        TeacherReportReviewView.as_view(),
        name="report_review",
    ),
    path(
        "internships/<int:pk>/evaluation/",
        TeacherEvaluationView.as_view(),
        name="evaluation",
    ),
]
