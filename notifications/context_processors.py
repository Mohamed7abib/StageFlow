from .models import Notification


def unread_notification_count(request):
    count = 0
    if request.user.is_authenticated:
        count = Notification.objects.filter(
            recipient=request.user,
            is_read=False,
        ).count()
    return {"notification_unread_count": count}
