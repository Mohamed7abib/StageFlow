from django.urls import path

from .views import StudentProfileView

app_name = "students"

urlpatterns = [
    path("profile/", StudentProfileView.as_view(), name="profile_edit"),
]
