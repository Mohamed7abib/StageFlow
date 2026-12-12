from datetime import timedelta
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from applications.models import InternshipApplication
from applications.services import transition_application
from companies.models import CompanyProfile
from internships.models import InternshipOffer
from notifications.models import Notification
from students.models import StudentProfile
from .models import (
    Evaluation,
    Internship,
    InternshipReport,
    SupervisionAssignment,
    TeacherProfile,
)


class SupervisionModuleTests(TestCase):
    password = "Supervision-Module-Password-2026"

    def setUp(self):
        user_model = get_user_model()
        self.teacher_user = user_model.objects.create_user(
            email="supervisor@stageflow.test",
            password=self.password,
            role="teacher",
            first_name="Tariq",
            last_name="Teacher",
        )
        self.teacher = TeacherProfile.objects.create(
            user=self.teacher_user,
            employee_number="T-001",
            specialization="Software Engineering",
        )
        self.other_teacher_user = user_model.objects.create_user(
            email="other-supervisor@stageflow.test",
            password=self.password,
            role="teacher",
        )
        self.other_teacher = TeacherProfile.objects.create(
            user=self.other_teacher_user,
            employee_number="T-002",
        )
        self.student_user = user_model.objects.create_user(
            email="intern@stageflow.test",
            password=self.password,
            role="student",
            first_name="Sami",
            last_name="Intern",
        )
        self.student = StudentProfile.objects.create(
            user=self.student_user,
            university="University of Tunis",
            specialization="Computer Science",
            academic_year="2026",
            skills="Python",
        )
        company_user = user_model.objects.create_user(
            email="internship-company@stageflow.test",
            password=self.password,
            role="company",
        )
        self.company = CompanyProfile.objects.create(
            user=company_user,
            name="Internship Company",
            industry="Software",
            location="Tunis",
            verification_status=CompanyProfile.VerificationStatus.VERIFIED,
        )
        offer = InternshipOffer.objects.create(
            company=self.company,
            title="Supervised internship",
            description="Supervision tests.",
            domain="Software",
            location="Tunis",
            application_deadline=timezone.localdate() + timedelta(days=14),
            is_active=True,
        )
        application = InternshipApplication.objects.create(
            student=self.student,
            offer=offer,
            status=InternshipApplication.Status.PENDING,
        )
        transition_application(
            application_id=application.pk,
            actor=self.company.user,
            new_status=InternshipApplication.Status.ACCEPTED,
        )
        self.internship = Internship.objects.get(application=application)
        self.assignment = SupervisionAssignment.objects.create(
            internship=self.internship,
            teacher=self.teacher,
        )

    def test_student_can_view_assigned_supervisor_and_internship(self):
        self.client.force_login(self.student_user)
        response = self.client.get(reverse("supervision:student_internships"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.teacher_user.get_full_name())
        self.assertContains(response, self.internship.application.offer.title)

    def test_student_can_submit_pdf_report_and_teacher_is_notified(self):
        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                self.client.force_login(self.student_user)
                response = self.client.post(
                    reverse("supervision:report_create", args=(self.internship.pk,)),
                    {
                        "title": "Project progress report",
                        "summary": "Completed the first milestone.",
                        "file": SimpleUploadedFile(
                            "report.pdf",
                            b"%PDF-1.4 report content",
                            content_type="application/pdf",
                        ),
                    },
                )
                self.assertRedirects(
                    response,
                    reverse("supervision:student_internships"),
                )
                report = InternshipReport.objects.get(internship=self.internship)
                self.assertEqual(report.status, InternshipReport.Status.PENDING)
                self.assertTrue(
                    Notification.objects.filter(
                        recipient=self.teacher_user,
                        title="Internship report submitted",
                    ).exists()
                )

    def test_invalid_report_file_is_rejected(self):
        self.client.force_login(self.student_user)
        response = self.client.post(
            reverse("supervision:report_create", args=(self.internship.pk,)),
            {
                "title": "Invalid report",
                "summary": "",
                "file": SimpleUploadedFile(
                    "report.pdf",
                    b"not a PDF",
                    content_type="application/pdf",
                ),
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The uploaded report is not a valid PDF file.")
        self.assertFalse(InternshipReport.objects.exists())

    def test_assigned_teacher_can_approve_report_and_student_is_notified(self):
        report = InternshipReport.objects.create(
            internship=self.internship,
            title="Reviewable report",
            file=SimpleUploadedFile(
                "review.pdf",
                b"%PDF-1.4 review",
                content_type="application/pdf",
            ),
        )
        self.client.force_login(self.teacher_user)
        response = self.client.post(
            reverse("supervision:report_review", args=(report.pk,)),
            {"status": InternshipReport.Status.APPROVED, "feedback": "Good work."},
        )
        self.assertRedirects(
            response,
            reverse("supervision:report_review", args=(report.pk,)),
        )
        report.refresh_from_db()
        self.assertEqual(report.status, InternshipReport.Status.APPROVED)
        self.assertEqual(report.reviewed_by, self.teacher)
        self.assertTrue(
            Notification.objects.filter(
                recipient=self.student_user,
                title="Internship report feedback",
            ).exists()
        )

    def test_correction_request_requires_feedback(self):
        report = InternshipReport.objects.create(
            internship=self.internship,
            title="Needs changes",
            file=SimpleUploadedFile(
                "changes.pdf",
                b"%PDF-1.4 report",
                content_type="application/pdf",
            ),
        )
        self.client.force_login(self.teacher_user)
        response = self.client.post(
            reverse("supervision:report_review", args=(report.pk,)),
            {"status": InternshipReport.Status.REVISION, "feedback": ""},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Provide feedback when requesting corrections.")
        report.refresh_from_db()
        self.assertEqual(report.status, InternshipReport.Status.PENDING)

    def test_unassigned_teacher_cannot_view_or_review_student_report(self):
        report = InternshipReport.objects.create(
            internship=self.internship,
            title="Private report",
            file=SimpleUploadedFile(
                "private.pdf",
                b"%PDF-1.4 private",
                content_type="application/pdf",
            ),
        )
        self.client.force_login(self.other_teacher_user)
        self.assertEqual(
            self.client.get(
                reverse("supervision:report_review", args=(report.pk,)),
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.get(
                reverse("supervision:report_download", args=(report.pk,)),
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.get(
                reverse("supervision:student_detail", args=(self.student.pk,)),
            ).status_code,
            404,
        )

    def test_student_cannot_access_another_students_internship(self):
        other_user = get_user_model().objects.create_user(
            email="unrelated-student@stageflow.test",
            password=self.password,
            role="student",
        )
        self.client.force_login(other_user)
        self.assertEqual(
            self.client.get(
                reverse("supervision:report_create", args=(self.internship.pk,)),
            ).status_code,
            404,
        )

    def test_assigned_teacher_can_evaluate_and_student_can_view_evaluation(self):
        self.client.force_login(self.teacher_user)
        response = self.client.post(
            reverse("supervision:evaluation", args=(self.internship.pk,)),
            {
                "score": "87.50",
                "strengths": "Strong analysis.",
                "improvements": "More testing.",
                "comments": "Good progress.",
            },
        )
        self.assertRedirects(
            response,
            reverse("supervision:student_detail", args=(self.student.pk,)),
        )
        evaluation = Evaluation.objects.get(internship=self.internship)
        self.assertEqual(evaluation.score, 87.5)
        self.assertTrue(
            Notification.objects.filter(
                recipient=self.student_user,
                title="Internship evaluation completed",
            ).exists()
        )

        self.client.force_login(self.student_user)
        student_page = self.client.get(reverse("supervision:student_internships"))
        self.assertContains(student_page, "87.50")

    def test_teacher_cannot_evaluate_unassigned_internship(self):
        other_user = get_user_model().objects.create_user(
            email="not-assigned@stageflow.test",
            password=self.password,
            role="teacher",
        )
        TeacherProfile.objects.create(user=other_user, employee_number="T-003")
        self.client.force_login(other_user)
        self.assertEqual(
            self.client.get(
                reverse("supervision:evaluation", args=(self.internship.pk,)),
            ).status_code,
            404,
        )

    def test_teacher_dashboard_statistics_are_database_backed(self):
        self.client.force_login(self.teacher_user)
        response = self.client.get(reverse("core:teacher_dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["teacher_stats"]["assigned_students"], 1)
        self.assertEqual(response.context["teacher_stats"]["active_internships"], 1)

    def test_duplicate_supervisor_assignment_is_prevented(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                SupervisionAssignment.objects.create(
                    internship=self.internship,
                    teacher=self.teacher,
                )
