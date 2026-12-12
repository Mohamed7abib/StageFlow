from django.urls import path

from .views import (
    CompanyOfferCreateView,
    CompanyOfferDeactivateView,
    CompanyOfferListView,
    CompanyOfferUpdateView,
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
]
