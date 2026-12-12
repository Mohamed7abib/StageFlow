from django.contrib.auth import get_user_model
from django.test import TestCase


class UserModelTests(TestCase):
    def test_create_user_with_email_and_default_role(self):
        user = get_user_model().objects.create_user(
            email="student@example.com",
            password="Safe-Test-Password-123",
        )

        self.assertEqual(user.email, "student@example.com")
        self.assertEqual(user.role, "student")
        self.assertTrue(user.check_password("Safe-Test-Password-123"))
        self.assertTrue(user.is_active)

    def test_create_superuser_has_administrator_role(self):
        user = get_user_model().objects.create_superuser(
            email="admin@example.com",
            password="Safe-Admin-Password-123",
        )

        self.assertEqual(user.role, "admin")
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
