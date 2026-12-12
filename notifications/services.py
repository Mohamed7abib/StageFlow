from django.contrib.contenttypes.models import ContentType

from .models import Notification


def create_notification(*, recipient, title, message, related_object=None):
    notification = Notification(
        recipient=recipient,
        title=title,
        message=message,
    )
    if related_object is not None:
        notification.content_type = ContentType.objects.get_for_model(related_object)
        notification.object_id = related_object.pk
    notification.save()
    return notification
