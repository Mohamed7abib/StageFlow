from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.generic import ListView

from .models import Notification


class NotificationListView(LoginRequiredMixin, ListView):
    template_name = "notifications/notification_list.html"
    context_object_name = "notifications"
    paginate_by = 20

    def get_queryset(self):
        notifications = Notification.objects.filter(
            recipient=self.request.user,
        ).order_by("-created_at", "-pk")
        state = self.request.GET.get("state", "all")
        if state == "read":
            notifications = notifications.filter(is_read=True)
        elif state == "unread":
            notifications = notifications.filter(is_read=False)
        return notifications

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        state = self.request.GET.get("state", "all")
        context["state_filter"] = state if state in {"all", "read", "unread"} else "all"
        return context


class NotificationStateView(LoginRequiredMixin, View):
    def post(self, request, pk, is_read):
        notification = get_object_or_404(
            Notification,
            pk=pk,
            recipient=request.user,
        )
        notification.is_read = is_read
        notification.save(update_fields=("is_read",))
        state = "read" if is_read else "unread"
        messages.success(request, f"Notification marked as {state}.")
        return redirect("notifications:list")


class MarkAllNotificationsReadView(LoginRequiredMixin, View):
    def post(self, request):
        updated_count = Notification.objects.filter(
            recipient=request.user,
            is_read=False,
        ).update(is_read=True)
        if updated_count:
            messages.success(request, "All notifications marked as read.")
        else:
            messages.info(request, "You have no unread notifications.")
        return redirect("notifications:list")
