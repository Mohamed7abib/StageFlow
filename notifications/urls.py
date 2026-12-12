from django.urls import path

from .views import (
    MarkAllNotificationsReadView,
    NotificationListView,
    NotificationStateView,
)

app_name = "notifications"

urlpatterns = [
    path("", NotificationListView.as_view(), name="list"),
    path("mark-all-read/", MarkAllNotificationsReadView.as_view(), name="mark_all_read"),
    path("<int:pk>/read/", NotificationStateView.as_view(), {"is_read": True}, name="mark_read"),
    path("<int:pk>/unread/", NotificationStateView.as_view(), {"is_read": False}, name="mark_unread"),
]
