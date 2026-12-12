from datetime import timedelta
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from companies.models import CompanyProfile
from internships.models import InternshipOffer
from notifications.models import Notification
from students.models import StudentProfile
from supervision.models import Internship
from .models import ApplicationDocument, InternshipApplication
from .services import transition_application


class ApplicationWorkflowTests(TestCase):
    password = "Application-Workflow-Password-2026"

    def setUp(self):
        user_model = get_user_model()
        self.company_user = user_model.objects.create_user(
            email="workflow-company@test.local",
            password=self.password,
            role="company",
        )
        self.company = CompanyProfile.objects.create(
            user=self.company_user,
            name="Workflow Labs",
            industry="Software",
            location="Tunis",
            verification_status=CompanyProfile.VerificationStatus.VERIFIED,
        )
        self.student_user = user_model.objects.create_user(
            email="workflow-student@test.local",
            password=self.password,
            role="student",
        )
        self.student = StudentProfile.objects.create(
            user=self.student_user,
            university="University",
            specialization="Computer Science",
            academic_year="2026",
        )
        self.offer = InternshipOffer.objects.create(
            company=self.company,
            title="Workflow internship",
            description="Application workflow test.",
            domain="Software",
            location="Tunis",
            application_deadline=timezone.localdate() + timedelta(days=14),
            available_positions=1,
            is_active=True,
        )
        self.application = InternshipApplication.objects.create(
            student=self.student,
            offer=self.offer,
        )

    def test_company_can_only_review_its_own_applications(self):
        other_user = get_user_model().objects.create_user(
            email="unrelated@test.local",
            password=self.password,
            role="company",
        )
        CompanyProfile.objects.create(
            user=other_user,
            name="Unrelated",
            industry="Other",
            location="Sfax",
        )
        self.client.force_login(other_user)
        response = self.client.get(reverse("companies:application_list"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, self.offer.title)
        self.assertEqual(
            self.client.get(
                reverse("companies:application_detail", args=(self.application.pk,)),
            ).status_code,
            404,
        )

    def test_company_application_status_change_sends_student_notification(self):
        self.client.force_login(self.company_user)
        response = self.client.post(
            reverse("companies:application_status", args=(self.application.pk,)),
            {"status": InternshipApplication.Status.UNDER_REVIEW},
        )
        self.assertRedirects(
            response,
            reverse("companies:application_detail", args=(self.application.pk,)),
        )
        self.application.refresh_from_db()
        self.assertEqual(self.application.status, InternshipApplication.Status.UNDER_REVIEW)
        notification = Notification.objects.get(recipient=self.student_user)
        self.assertEqual(notification.related_object, self.application)

    def test_company_can_accept_within_capacity_but_not_over_capacity(self):
        second_user = get_user_model().objects.create_user(
            email="second-student@test.local",
            password=self.password,
            role="student",
        )
        second_student = StudentProfile.objects.create(
            user=second_user,
            university="University",
            specialization="IT",
            academic_year="2026",
        )
        second_application = InternshipApplication.objects.create(
            student=second_student,
            offer=self.offer,
        )
        self.client.force_login(self.company_user)
        self.client.post(
            reverse("companies:application_status", args=(self.application.pk,)),
            {"status": InternshipApplication.Status.ACCEPTED},
        )
        self.application.refresh_from_db()
        self.assertEqual(self.application.status, InternshipApplication.Status.ACCEPTED)
        self.assertTrue(Internship.objects.filter(application=self.application).exists())

        response = self.client.post(
            reverse("companies:application_status", args=(second_application.pk,)),
            {"status": InternshipApplication.Status.ACCEPTED},
        )
        self.assertRedirects(
            response,
            reverse("companies:application_detail", args=(second_application.pk,)),
        )
        second_application.refresh_from_db()
        self.assertEqual(second_application.status, InternshipApplication.Status.PENDING)
        self.assertTrue(
            Notification.objects.filter(
                recipient=self.student_user,
                title="Application status updated",
            ).exists()
        )

    def test_company_cannot_accept_rejected_or_withdrawn_application(self):
        self.application.status = InternshipApplication.Status.REJECTED
        self.application.save(update_fields=("status",))
        self.client.force_login(self.company_user)
        self.client.post(
            reverse("companies:application_status", args=(self.application.pk,)),
            {"status": InternshipApplication.Status.ACCEPTED},
        )
        self.application.refresh_from_db()
        self.assertEqual(self.application.status, InternshipApplication.Status.REJECTED)

    def test_admin_cannot_reject_accepted_application_and_orphan_internship(self):
        admin = get_user_model().objects.create_superuser(
            email="workflow-admin@test.local",
            password=self.password,
        )
        transition_application(
            application_id=self.application.pk,
            actor=self.company_user,
            new_status=InternshipApplication.Status.ACCEPTED,
        )
        with self.assertRaises(ValidationError):
            transition_application(
                application_id=self.application.pk,
                actor=admin,
                new_status=InternshipApplication.Status.REJECTED,
            )
        self.application.refresh_from_db()
        self.assertEqual(self.application.status, InternshipApplication.Status.ACCEPTED)
        self.assertTrue(Internship.objects.filter(application=self.application).exists())

    def test_supporting_pdf_is_private_and_accessible_to_student_and_offer_owner(self):
        self.application.delete()
        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                self.client.force_login(self.student_user)
                response = self.client.post(
                    reverse("students:apply", args=(self.offer.pk,)),
                    {
                        "cover_message": "Interested",
                        "documents": [
                            SimpleUploadedFile(
                                "portfolio.pdf",
                                b"%PDF-1.4 portfolio content",
                                content_type="application/pdf",
                            ),
                        ],
                    },
                )
                self.assertRedirects(response, reverse("students:application_history"))
                application = InternshipApplication.objects.get(student=self.student)
                document = application.documents.get()

                student_download = self.client.get(
                    reverse("applications:document_download", args=(document.pk,)),
                )
                self.assertEqual(student_download.status_code, 200)
                student_download.close()

                self.client.force_login(self.company_user)
                company_download = self.client.get(
                    reverse("applications:document_download", args=(document.pk,)),
                )
                self.assertEqual(company_download.status_code, 200)
                company_download.close()

    def test_unrelated_company_cannot_download_application_documents_or_cv(self):
        document = ApplicationDocument.objects.create(
            application=self.application,
            title="support.pdf",
            file=SimpleUploadedFile(
                "support.pdf",
                b"%PDF-1.4 content",
                content_type="application/pdf",
            ),
        )
        unrelated_user = get_user_model().objects.create_user(
            email="outsider@test.local",
            password=self.password,
            role="company",
        )
        CompanyProfile.objects.create(
            user=unrelated_user,
            name="Outsider",
            industry="Other",
            location="Sousse",
        )
        self.client.force_login(unrelated_user)
        self.assertEqual(
            self.client.get(
                reverse("applications:document_download", args=(document.pk,)),
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.get(
                reverse("companies:applicant_cv_download", args=(self.application.pk,)),
            ).status_code,
            404,
        )

    def test_application_document_upload_rejects_invalid_pdf(self):
        self.application.delete()
        self.client.force_login(self.student_user)
        response = self.client.post(
            reverse("students:apply", args=(self.offer.pk,)),
            {
                "cover_message": "Interested",
                "documents": [
                    SimpleUploadedFile(
                        "bad.pdf",
                        b"not a pdf",
                        content_type="application/pdf",
                    ),
                ],
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "The uploaded supporting document is not a valid PDF file.",
        )
        self.assertFalse(InternshipApplication.objects.filter(student=self.student).exists())
        self.assertFalse(ApplicationDocument.objects.exists())
