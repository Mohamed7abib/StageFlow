from django.urls import path

from .views import (
    InternshipApplicationCreateView,
    InternshipOfferDetailView,
    InternshipOfferListView,
    StudentApplicationHistoryView,
    StudentApplicationWithdrawView,
    StudentCVDownloadView,
    StudentProfileView,
)

app_name = "students"

urlpatterns = [
    path("profile/", StudentProfileView.as_view(), name="profile_edit"),
    path("profile/cv/", StudentCVDownloadView.as_view(), name="cv_download"),
    path("internships/", InternshipOfferListView.as_view(), name="offer_list"),
    path("internships/<int:pk>/", InternshipOfferDetailView.as_view(), name="offer_detail"),
    path("internships/<int:pk>/apply/", InternshipApplicationCreateView.as_view(), name="apply"),
    path("applications/", StudentApplicationHistoryView.as_view(), name="application_history"),
    path(
        "applications/<int:pk>/withdraw/",
        StudentApplicationWithdrawView.as_view(),
        name="application_withdraw",
    ),
]
