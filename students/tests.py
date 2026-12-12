from datetime import timedelta
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from applications.models import InternshipApplication
from companies.models import CompanyProfile
from internships.models import InternshipOffer
from .models import StudentProfile


class StudentModuleTests(TestCase):
    password = "Student-Module-Password-2026"

    def setUp(self):
        self.student_user = get_user_model().objects.create_user(
            email="student@stageflow.test",
            password=self.password,
            role="student",
            first_name="Amina",
            last_name="Student",
        )
        self.student = StudentProfile.objects.create(
            user=self.student_user,
            university="University of Tunis",
            specialization="Computer Science",
            academic_year="2025-2026",
            skills="Python, Django",
        )
        company_user = get_user_model().objects.create_user(
            email="company@stageflow.test",
            password=self.password,
            role="company",
        )
        self.company = CompanyProfile.objects.create(
            user=company_user,
            name="Verified Tech",
            industry="Software",
            location="Tunis",
            verification_status=CompanyProfile.VerificationStatus.VERIFIED,
        )
        self.offer = self.create_offer()

    def create_offer(self, **overrides):
        values = {
            "company": self.company,
            "title": "Django Developer Intern",
            "description": "Build web applications with Django.",
            "requirements": "Python and databases",
            "domain": "Software",
            "location": "Tunis",
            "internship_type": InternshipOffer.InternshipType.INTERNSHIP,
            "application_deadline": timezone.localdate() + timedelta(days=14),
            "available_positions": 2,
            "is_active": True,
        }
        values.update(overrides)
        return InternshipOffer.objects.create(**values)

    def test_student_profile_updates_academic_and_skills_information(self):
        self.client.force_login(self.student_user)
        response = self.client.post(
            reverse("students:profile_edit"),
            {
                "university": "Carthage University",
                "specialization": "Information Systems",
                "academic_year": "2026-2027",
                "skills": "Python, PostgreSQL, Django",
                "professional_summary": "Final year student",
                "phone": "+21600000000",
            },
        )

        self.assertRedirects(response, reverse("students:profile_edit"))
        self.student.refresh_from_db()
        self.assertEqual(self.student.university, "Carthage University")
        self.assertEqual(self.student.skills, "Python, PostgreSQL, Django")

    def test_student_can_upload_and_download_pdf_cv_privately(self):
        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                self.client.force_login(self.student_user)
                response = self.client.post(
                    reverse("students:profile_edit"),
                    {
                        "university": self.student.university,
                        "specialization": self.student.specialization,
                        "academic_year": self.student.academic_year,
                        "skills": self.student.skills,
                        "professional_summary": "",
                        "phone": "",
                        "cv": SimpleUploadedFile(
                            "resume.pdf",
                            b"%PDF-1.4 valid pdf data",
                            content_type="application/pdf",
                        ),
                    },
                )
                self.assertRedirects(response, reverse("students:profile_edit"))
                download = self.client.get(reverse("students:cv_download"))
                self.assertEqual(download.status_code, 200)
                self.assertEqual(download["Content-Type"], "application/pdf")
                self.assertIn("attachment", download["Content-Disposition"])
                download.close()

    def test_non_pdf_upload_is_rejected(self):
        self.client.force_login(self.student_user)
        response = self.client.post(
            reverse("students:profile_edit"),
            {
                "university": self.student.university,
                "specialization": self.student.specialization,
                "academic_year": self.student.academic_year,
                "skills": self.student.skills,
                "professional_summary": "",
                "phone": "",
                "cv": SimpleUploadedFile(
                    "resume.txt",
                    b"not a pdf",
                    content_type="text/plain",
                ),
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The CV must be a PDF file.")
        self.assertFalse(StudentProfile.objects.get(pk=self.student.pk).cv)

    def test_pdf_extension_with_invalid_signature_is_rejected(self):
        self.client.force_login(self.student_user)
        response = self.client.post(
            reverse("students:profile_edit"),
            {
                "university": self.student.university,
                "specialization": self.student.specialization,
                "academic_year": self.student.academic_year,
                "skills": self.student.skills,
                "professional_summary": "",
                "phone": "",
                "cv": SimpleUploadedFile(
                    "resume.pdf",
                    b"not really a pdf",
                    content_type="application/pdf",
                ),
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The uploaded CV is not a valid PDF file.")

    def test_oversized_pdf_is_rejected(self):
        self.client.force_login(self.student_user)
        response = self.client.post(
            reverse("students:profile_edit"),
            {
                "university": self.student.university,
                "specialization": self.student.specialization,
                "academic_year": self.student.academic_year,
                "skills": self.student.skills,
                "professional_summary": "",
                "phone": "",
                "cv": SimpleUploadedFile(
                    "resume.pdf",
                    b"%PDF-" + b"x" * (5 * 1024 * 1024),
                    content_type="application/pdf",
                ),
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The CV cannot exceed 5 MB.")

    def test_other_roles_and_anonymous_users_cannot_access_student_profile_or_cv(self):
        company_user = self.company.user
        response = self.client.get(reverse("students:profile_edit"))
        self.assertEqual(response.status_code, 302)
        self.client.force_login(company_user)
        self.assertEqual(self.client.get(reverse("students:profile_edit")).status_code, 404)
        self.assertEqual(self.client.get(reverse("students:cv_download")).status_code, 404)

    def test_student_only_sees_offers_from_verified_companies_before_deadline(self):
        pending_user = get_user_model().objects.create_user(
            email="pending@stageflow.test",
            password=self.password,
            role="company",
        )
        pending_company = CompanyProfile.objects.create(
            user=pending_user,
            name="Pending Company",
            industry="Software",
            location="Sfax",
        )
        pending_offer = self.create_offer(
            company=pending_company,
            title="Pending company offer",
        )
        expired_offer = self.create_offer(
            title="Expired offer",
            application_deadline=timezone.localdate() - timedelta(days=1),
        )
        self.client.force_login(self.student_user)
        response = self.client.get(reverse("students:offer_list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.offer.title)
        self.assertNotContains(response, pending_offer.title)
        self.assertNotContains(response, expired_offer.title)

    def test_offer_search_filters_by_keyword_company_domain_location_and_type(self):
        matching = self.create_offer(
            title="Data Engineering PFE",
            domain="Data",
            location="Sousse",
            internship_type=InternshipOffer.InternshipType.FINAL_YEAR_PROJECT,
        )
        self.client.force_login(self.student_user)
        response = self.client.get(
            reverse("students:offer_list"),
            {
                "q": "Engineering",
                "company": "Verified",
                "domain": "Data",
                "location": "Sousse",
                "type": InternshipOffer.InternshipType.FINAL_YEAR_PROJECT,
            },
        )

        self.assertContains(response, matching.title)
        self.assertNotContains(response, self.offer.title)

    def test_student_can_view_offer_details(self):
        self.client.force_login(self.student_user)
        response = self.client.get(
            reverse("students:offer_detail", args=(self.offer.pk,)),
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.offer.description)
        self.assertContains(response, self.company.name)

    def test_student_can_apply_once_and_view_history(self):
        self.client.force_login(self.student_user)
        apply_url = reverse("students:apply", args=(self.offer.pk,))
        response = self.client.post(apply_url, {"cover_message": "I am interested."})
        self.assertRedirects(response, reverse("students:application_history"))
        self.assertEqual(InternshipApplication.objects.count(), 1)

        self.client.post(apply_url, {"cover_message": "Duplicate"})
        self.assertEqual(InternshipApplication.objects.count(), 1)
        history = self.client.get(reverse("students:application_history"))
        self.assertContains(history, self.offer.title)
        self.assertContains(history, "Pending")

    def test_student_cannot_apply_after_deadline_or_when_positions_filled(self):
        expired = self.create_offer(
            title="Expired opportunity",
            application_deadline=timezone.localdate() - timedelta(days=1),
        )
        full = self.create_offer(title="Filled opportunity", available_positions=1)
        InternshipApplication.objects.create(
            student=self.student,
            offer=full,
            status=InternshipApplication.Status.ACCEPTED,
        )
        other_user = get_user_model().objects.create_user(
            email="other@stageflow.test",
            password=self.password,
            role="student",
        )
        StudentProfile.objects.create(
            user=other_user,
            university="U",
            specialization="CS",
            academic_year="2026",
        )
        self.client.force_login(other_user)
        for offer in (expired, full):
            with self.subTest(offer=offer.title):
                response = self.client.post(
                    reverse("students:apply", args=(offer.pk,)),
                    {"cover_message": "Interested"},
                )
                self.assertEqual(response.status_code, 302)
        self.assertEqual(InternshipApplication.objects.count(), 1)

    def test_student_can_withdraw_own_pending_application_only(self):
        application = InternshipApplication.objects.create(
            student=self.student,
            offer=self.offer,
        )
        self.client.force_login(self.student_user)
        response = self.client.post(
            reverse("students:application_withdraw", args=(application.pk,)),
        )
        self.assertRedirects(response, reverse("students:application_history"))
        application.refresh_from_db()
        self.assertEqual(application.status, InternshipApplication.Status.WITHDRAWN)

    def test_student_cannot_read_or_withdraw_another_students_application(self):
        other_user = get_user_model().objects.create_user(
            email="another@stageflow.test",
            password=self.password,
            role="student",
        )
        other_student = StudentProfile.objects.create(
            user=other_user,
            university="Other University",
            specialization="IT",
            academic_year="2026",
        )
        application = InternshipApplication.objects.create(
            student=other_student,
            offer=self.offer,
        )
        self.client.force_login(self.student_user)
        response = self.client.post(
            reverse("students:application_withdraw", args=(application.pk,)),
        )
        self.assertEqual(response.status_code, 404)
        self.assertFalse(
            InternshipApplication.objects.filter(
                pk=application.pk,
                status=InternshipApplication.Status.WITHDRAWN,
            ).exists()
        )

    def test_student_dashboard_uses_database_counts_and_recent_items(self):
        InternshipApplication.objects.create(
            student=self.student,
            offer=self.offer,
        )
        self.client.force_login(self.student_user)
        response = self.client.get(reverse("core:student_dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["application_counts"]["total"], 1)
        self.assertEqual(response.context["application_counts"]["pending"], 1)
        self.assertEqual(len(response.context["recent_applications"]), 1)

    def test_company_role_cannot_browse_student_offers(self):
        self.client.force_login(self.company.user)
        self.assertEqual(
            self.client.get(reverse("students:offer_list")).status_code,
            404,
        )
