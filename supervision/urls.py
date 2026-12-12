from django.urls import path

from .views import TeacherProfileView

app_name = "supervision"

urlpatterns = [
    path("profile/", TeacherProfileView.as_view(), name="profile_edit"),
]
