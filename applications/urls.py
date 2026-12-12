from django.urls import path

from .views import ApplicationDocumentDownloadView

app_name = "applications"

urlpatterns = [
    path(
        "documents/<int:pk>/download/",
        ApplicationDocumentDownloadView.as_view(),
        name="document_download",
    ),
]
