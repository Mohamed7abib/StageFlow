from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta

from accounts.models import User
from applications.models import InternshipApplication
from companies.models import CompanyProfile
from internships.models import InternshipOffer
from notifications.models import Notification
from students.models import StudentProfile
from supervision.models import Internship
from .models import ActivityLog


class HomePageTests(TestCase):
    def test_home_page_loads(self):
        response = self.client.get(reverse("core:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "StageFlow")
        self.assertContains(response, "Internship and PFE Management")
        self.assertContains(response, reverse("accounts:student_register"))
        self.assertContains(response, reverse("accounts:company_register"))


class AdminDashboardTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            email="administrator@stageflow.test",
            password="Admin-Dashboard-Password-2026",
            role=User.Role.ADMIN,
            is_staff=True,
            is_superuser=True,
        )
        self.student = User.objects.create_user(
            email="dashboard-student@stageflow.test",
            password="Admin-Dashboard-Password-2026",
            role=User.Role.STUDENT,
        )
        self.company_user = User.objects.create_user(
            email="dashboard-company@stageflow.test",
            password="Admin-Dashboard-Password-2026",
            role=User.Role.COMPANY,
        )
        self.company = CompanyProfile.objects.create(
            user=self.company_user,
            name="Pending Company",
            industry="Software",
            location="Tunis",
        )
        self.offer = InternshipOffer.objects.create(
            company=self.company,
            title="Pending company offer",
            description="Not yet published.",
            domain="Software",
            location="Tunis",
            application_deadline=timezone.localdate() + timedelta(days=14),
        )

    def test_dashboard_shows_global_live_database_statistics_and_admin_links(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("core:admin_dashboard"))
        self.assertEqual(response.status_code, 200)
        stats = response.context["dashboard_stats"]
        self.assertEqual(stats["users"], 3)
        self.assertEqual(stats["students"], 1)
        self.assertEqual(stats["companies"], 1)
        self.assertEqual(stats["pending_companies"], 1)
        self.assertEqual(stats["offers"], 1)
        self.assertEqual(stats["published_offers"], 0)
        self.assertContains(response, reverse("admin:accounts_user_changelist"))
        self.assertContains(
            response,
            reverse("admin:companies_companyprofile_changelist"),
        )
        self.assertContains(
            response,
            reverse("admin:internships_internshipoffer_changelist"),
        )

    def test_admin_dashboard_is_hidden_from_non_staff_or_wrong_role(self):
        self.client.force_login(self.student)
        self.assertEqual(
            self.client.get(reverse("core:admin_dashboard")).status_code,
            404,
        )
        role_admin = User.objects.create_user(
            email="nonstaff-admin@stageflow.test",
            password="Admin-Dashboard-Password-2026",
            role=User.Role.ADMIN,
        )
        self.client.force_login(role_admin)
        self.assertEqual(
            self.client.get(reverse("core:admin_dashboard")).status_code,
            404,
        )

    def test_activity_log_records_successful_authenticated_writes_without_body(self):
        notification = Notification.objects.create(
            recipient=self.admin,
            title="Administration notice",
            message="Review an item.",
        )
        self.client.force_login(self.admin)
        self.client.post(
            reverse("notifications:mark_read", args=(notification.pk,)),
            {"private_field": "must not be logged"},
            REMOTE_ADDR="not-an-ip",
            HTTP_USER_AGENT="A" * 300,
        )
        activity = ActivityLog.objects.get(actor=self.admin)
        self.assertEqual(activity.action, "POST notifications:mark_read")
        self.assertIn("HTTP 302", activity.description)
        self.assertIsNone(activity.ip_address)
        self.assertEqual(len(activity.user_agent), 255)
        self.assertNotIn("must not be logged", activity.description)

    def test_activity_log_does_not_record_read_requests_or_failed_responses(self):
        self.client.force_login(self.admin)
        self.client.get(reverse("core:admin_dashboard"))
        self.assertFalse(ActivityLog.objects.exists())
        response = self.client.post(
            reverse("notifications:mark_read", args=(99999,)),
        )
        self.assertEqual(response.status_code, 404)
        self.assertFalse(ActivityLog.objects.exists())

    def test_application_admin_action_uses_the_workflow_service(self):
        student_profile = StudentProfile.objects.create(
            user=self.student,
            university="University of Tunis",
            specialization="Computer Science",
            academic_year="2026",
        )
        application = InternshipApplication.objects.create(
            student=student_profile,
            offer=self.offer,
        )
        self.client.force_login(self.admin)
        response = self.client.post(
            reverse("admin:applications_internshipapplication_changelist"),
            {
                "action": "accept_selected",
                "_selected_action": [str(application.pk)],
            },
        )
        self.assertEqual(response.status_code, 302)
        application.refresh_from_db()
        self.assertEqual(application.status, InternshipApplication.Status.ACCEPTED)
        self.assertTrue(Internship.objects.filter(application=application).exists())

    def test_offer_admin_publishing_requires_verified_company(self):
        self.client.force_login(self.admin)
        changelist = reverse("admin:internships_internshipoffer_changelist")
        post_data = {
            "action": "publish_verified_offers",
            "_selected_action": [str(self.offer.pk)],
        }
        self.client.post(changelist, post_data)
        self.offer.refresh_from_db()
        self.assertFalse(self.offer.is_active)

        self.company.verification_status = CompanyProfile.VerificationStatus.VERIFIED
        self.company.save(update_fields=("verification_status",))
        self.client.post(changelist, post_data)
        self.offer.refresh_from_db()
        self.assertTrue(self.offer.is_active)

    def test_company_verification_updates_notify_the_company(self):
        self.client.force_login(self.admin)
        changelist = reverse("admin:companies_companyprofile_changelist")
        self.client.post(
            changelist,
            {
                "action": "verify_companies",
                "_selected_action": [str(self.company.pk)],
            },
        )
        self.company.refresh_from_db()
        self.assertEqual(
            self.company.verification_status,
            CompanyProfile.VerificationStatus.VERIFIED,
        )
        notification = Notification.objects.get(recipient=self.company_user)
        self.assertEqual(notification.title, "Company verification approved")
        self.assertEqual(notification.related_object, self.company)
