from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from .models import Notification


class NotificationCenterTests(TestCase):
    password = "Notification-Center-Password-2026"

    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(
            email="recipient@stageflow.test",
            password=self.password,
            role="student",
        )
        self.other_user = user_model.objects.create_user(
            email="another-recipient@stageflow.test",
            password=self.password,
            role="company",
        )
        self.notification = Notification.objects.create(
            recipient=self.user,
            title="Application updated",
            message="Your application is now under review.",
        )
        self.other_notification = Notification.objects.create(
            recipient=self.other_user,
            title="Private company update",
            message="This notification belongs to another account.",
        )

    def test_notification_history_is_login_required(self):
        response = self.client.get(reverse("notifications:list"))
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('notifications:list')}",
        )

    def test_notification_history_and_unread_badge_are_recipient_scoped(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("notifications:list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.notification.title)
        self.assertNotContains(response, self.other_notification.title)
        self.assertEqual(response.context["notification_unread_count"], 1)

    def test_history_can_filter_read_and_unread_records(self):
        read_notification = Notification.objects.create(
            recipient=self.user,
            title="Already read",
            message="Read update.",
            is_read=True,
        )
        self.client.force_login(self.user)
        unread_response = self.client.get(
            reverse("notifications:list"),
            {"state": "unread"},
        )
        self.assertContains(unread_response, self.notification.title)
        self.assertNotContains(unread_response, read_notification.title)

        read_response = self.client.get(
            reverse("notifications:list"),
            {"state": "read"},
        )
        self.assertContains(read_response, read_notification.title)
        self.assertNotContains(read_response, self.notification.title)

    def test_list_is_paginated_and_html_is_escaped(self):
        for index in range(21):
            Notification.objects.create(
                recipient=self.user,
                title=f"Update {index}",
                message="<script>alert('unsafe')</script>",
            )
        self.client.force_login(self.user)
        response = self.client.get(
            reverse("notifications:list"),
            {"state": "unread"},
        )
        self.assertEqual(response.context["paginator"].count, 22)
        self.assertEqual(len(response.context["notifications"]), 20)
        self.assertContains(response, "?page=2&amp;state=unread")
        self.assertNotContains(response, "<script>alert")
        self.assertContains(response, "&lt;script&gt;")

    def test_read_and_unread_state_changes_require_post_and_owner(self):
        self.client.force_login(self.user)
        read_url = reverse("notifications:mark_read", args=(self.notification.pk,))
        self.assertEqual(self.client.get(read_url).status_code, 405)
        response = self.client.post(read_url)
        self.assertRedirects(response, reverse("notifications:list"))
        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)

        unread_url = reverse("notifications:mark_unread", args=(self.notification.pk,))
        self.client.post(unread_url)
        self.notification.refresh_from_db()
        self.assertFalse(self.notification.is_read)

        other_url = reverse(
            "notifications:mark_read",
            args=(self.other_notification.pk,),
        )
        self.assertEqual(self.client.post(other_url).status_code, 404)
        self.other_notification.refresh_from_db()
        self.assertFalse(self.other_notification.is_read)

    def test_mark_all_read_only_updates_current_users_notifications(self):
        user_unread = Notification.objects.create(
            recipient=self.user,
            title="Second update",
            message="Unread.",
        )
        self.client.force_login(self.user)
        response = self.client.post(reverse("notifications:mark_all_read"))
        self.assertRedirects(response, reverse("notifications:list"))

        self.notification.refresh_from_db()
        user_unread.refresh_from_db()
        self.other_notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)
        self.assertTrue(user_unread.is_read)
        self.assertFalse(self.other_notification.is_read)

    def test_notification_state_changes_enforce_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        read_url = reverse("notifications:mark_read", args=(self.notification.pk,))
        self.assertEqual(client.post(read_url).status_code, 403)
        self.notification.refresh_from_db()
        self.assertFalse(self.notification.is_read)

        client.get(reverse("notifications:list"))
        csrf_token = client.cookies["csrftoken"].value
        response = client.post(
            read_url,
            HTTP_X_CSRFTOKEN=csrf_token,
        )
        self.assertEqual(response.status_code, 302)
        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)
