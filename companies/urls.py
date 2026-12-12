from django.urls import path

from .views import CompanyProfileView

app_name = "companies"

urlpatterns = [
    path("profile/", CompanyProfileView.as_view(), name="profile_edit"),
]
