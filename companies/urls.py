from django.urls import path

from .views import (
    CompanyOfferCreateView,
    CompanyOfferDeactivateView,
    CompanyOfferListView,
    CompanyOfferUpdateView,
    CompanyApplicationDetailView,
    CompanyApplicationListView,
    CompanyApplicationStatusView,
    CompanyApplicantCVDownloadView,
    CompanyProfileView,
)

app_name = "companies"

urlpatterns = [
    path("profile/", CompanyProfileView.as_view(), name="profile_edit"),
    path("offers/", CompanyOfferListView.as_view(), name="offer_list"),
    path("offers/new/", CompanyOfferCreateView.as_view(), name="offer_create"),
    path("offers/<int:pk>/edit/", CompanyOfferUpdateView.as_view(), name="offer_edit"),
    path(
        "offers/<int:pk>/deactivate/",
        CompanyOfferDeactivateView.as_view(),
        name="offer_deactivate",
    ),
    path("applications/", CompanyApplicationListView.as_view(), name="application_list"),
    path(
        "applications/<int:pk>/",
        CompanyApplicationDetailView.as_view(),
        name="application_detail",
    ),
    path(
        "applications/<int:pk>/status/",
        CompanyApplicationStatusView.as_view(),
        name="application_status",
    ),
    path(
        "applications/<int:pk>/cv/",
        CompanyApplicantCVDownloadView.as_view(),
        name="applicant_cv_download",
    ),
]
