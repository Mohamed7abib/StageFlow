from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from companies.models import CompanyProfile
from students.models import StudentProfile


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


class AuthenticationTests(TestCase):
    password = "StageFlow-Test-Password-2026"

    def create_user(self, role="student", email="user@example.com", active=True):
        return get_user_model().objects.create_user(
            email=email,
            password=self.password,
            role=role,
            is_active=active,
        )

    def test_student_registration_sets_student_role(self):
        response = self.client.post(
            reverse("accounts:student_register"),
            {
                "first_name": "Sara",
                "last_name": "Student",
                "email": "sara@example.com",
                "password1": self.password,
                "password2": self.password,
                "role": "admin",
            },
        )

        self.assertRedirects(response, reverse("students:profile_edit"))
        user = get_user_model().objects.get(email="sara@example.com")
        self.assertEqual(user.role, "student")
        self.assertTrue(user.is_authenticated)

    def test_company_registration_creates_pending_company_profile(self):
        response = self.client.post(
            reverse("accounts:company_register"),
            {
                "first_name": "Company",
                "last_name": "Owner",
                "email": "company@example.com",
                "password1": self.password,
                "password2": self.password,
                "company_name": "Example Company",
                "industry": "Technology",
                "location": "Tunis",
                "website": "https://example.com",
                "role": "admin",
            },
        )

        self.assertRedirects(response, reverse("companies:profile_edit"))
        user = get_user_model().objects.get(email="company@example.com")
        profile = CompanyProfile.objects.get(user=user)
        self.assertEqual(user.role, "company")
        self.assertEqual(profile.verification_status, "pending")
        self.assertFalse(profile.is_verified)

    def test_login_redirects_to_role_dashboard(self):
        student = self.create_user(role="student", email="student@example.com")
        response = self.client.post(
            reverse("accounts:login"),
            {"username": student.email, "password": self.password},
        )
        self.assertRedirects(
            response,
            reverse("core:dashboard"),
            fetch_redirect_response=False,
        )
        self.assertRedirects(
            self.client.get(reverse("core:dashboard")),
            reverse("core:student_dashboard"),
        )

    def test_logout_logs_out_user(self):
        user = self.create_user()
        self.client.login(username=user.email, password=self.password)
        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, reverse("core:home"))
        self.assertFalse("_auth_user_id" in self.client.session)

    def test_inactive_user_cannot_login(self):
        user = self.create_user(email="inactive@example.com", active=False)
        response = self.client.post(
            reverse("accounts:login"),
            {"username": user.email, "password": self.password},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please enter a correct")

    def test_student_profile_can_be_created_and_edited(self):
        user = self.create_user(email="profile@example.com")
        self.client.force_login(user)
        response = self.client.post(
            reverse("students:profile_edit"),
            {
                "university": "Test University",
                "specialization": "Computer Science",
                "academic_year": "2026",
                "skills": "Python, Django",
                "professional_summary": "Backend student",
                "phone": "+21600000000",
            },
        )
        self.assertRedirects(response, reverse("students:profile_edit"))
        profile = StudentProfile.objects.get(user=user)
        self.assertEqual(profile.university, "Test University")

    def test_company_profile_edit_requires_company_role(self):
        student = self.create_user(role="student", email="wrong@example.com")
        self.client.force_login(student)
        response = self.client.get(reverse("companies:profile_edit"))
        self.assertEqual(response.status_code, 404)

    def test_student_cannot_open_company_dashboard(self):
        student = self.create_user(role="student", email="student2@example.com")
        self.client.force_login(student)
        response = self.client.get(reverse("core:company_dashboard"))
        self.assertEqual(response.status_code, 404)

    def test_teacher_dashboard_requires_teacher_role(self):
        company = self.create_user(role="company", email="company2@example.com")
        self.client.force_login(company)
        response = self.client.get(reverse("core:teacher_dashboard"))
        self.assertEqual(response.status_code, 404)

    def test_anonymous_protected_view_redirects_to_login(self):
        response = self.client.get(reverse("accounts:account_settings"))
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('accounts:account_settings')}",
        )

    def test_password_reset_page_is_available(self):
        response = self.client.get(reverse("accounts:password_reset"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Reset password")
