from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from applications.models import InternshipApplication
from internships.models import InternshipOffer
from students.models import StudentProfile
from .models import CompanyProfile


class CompanyModuleTests(TestCase):
    password = "Company-Module-Password-2026"

    def setUp(self):
        self.company_user = get_user_model().objects.create_user(
            email="owner@company.test",
            password=self.password,
            role="company",
        )
        self.company = CompanyProfile.objects.create(
            user=self.company_user,
            name="North Star Labs",
            industry="Software",
            location="Tunis",
            verification_status=CompanyProfile.VerificationStatus.VERIFIED,
        )
        self.other_user = get_user_model().objects.create_user(
            email="other@company.test",
            password=self.password,
            role="company",
        )
        self.other_company = CompanyProfile.objects.create(
            user=self.other_user,
            name="Other Labs",
            industry="Software",
            location="Sfax",
            verification_status=CompanyProfile.VerificationStatus.VERIFIED,
        )

    def offer_data(self, **overrides):
        data = {
            "title": "Backend developer internship",
            "description": "Work with Python and Django.",
            "requirements": "Python experience",
            "domain": "Software",
            "location": "Tunis",
            "internship_type": InternshipOffer.InternshipType.INTERNSHIP,
            "application_deadline": (timezone.localdate() + timedelta(days=30)).isoformat(),
            "start_date": "",
            "end_date": "",
            "available_positions": "2",
        }
        data.update(overrides)
        return data

    def test_verified_company_can_publish_an_offer(self):
        self.client.force_login(self.company_user)
        response = self.client.post(
            reverse("companies:offer_create"),
            self.offer_data(is_active="on"),
        )

        self.assertRedirects(response, reverse("companies:offer_list"))
        offer = InternshipOffer.objects.get(company=self.company)
        self.assertTrue(offer.is_active)

    def test_unverified_company_can_save_draft_but_cannot_publish(self):
        self.company.verification_status = CompanyProfile.VerificationStatus.PENDING
        self.company.save()
        self.client.force_login(self.company_user)

        draft_response = self.client.post(
            reverse("companies:offer_create"),
            self.offer_data(),
        )
        self.assertRedirects(draft_response, reverse("companies:offer_list"))
        draft = InternshipOffer.objects.get(company=self.company)
        self.assertFalse(draft.is_active)

        publish_response = self.client.post(
            reverse("companies:offer_create"),
            self.offer_data(title="Must not publish", is_active="on"),
        )
        self.assertEqual(publish_response.status_code, 200)
        self.assertContains(
            publish_response,
            "Only verified companies can publish internship offers.",
        )
        self.assertFalse(
            InternshipOffer.objects.filter(title="Must not publish").exists()
        )

    def test_company_can_edit_and_deactivate_its_own_offer(self):
        offer = InternshipOffer.objects.create(
            company=self.company,
            title="Existing offer",
            description="Description",
            domain="Software",
            location="Tunis",
            application_deadline=timezone.localdate() + timedelta(days=20),
            is_active=True,
        )
        self.client.force_login(self.company_user)
        edit_response = self.client.post(
            reverse("companies:offer_edit", args=(offer.pk,)),
            self.offer_data(title="Updated offer", is_active="on"),
        )
        self.assertRedirects(edit_response, reverse("companies:offer_list"))
        offer.refresh_from_db()
        self.assertEqual(offer.title, "Updated offer")

        deactivate_response = self.client.post(
            reverse("companies:offer_deactivate", args=(offer.pk,)),
        )
        self.assertRedirects(deactivate_response, reverse("companies:offer_list"))
        offer.refresh_from_db()
        self.assertFalse(offer.is_active)

    def test_company_cannot_edit_or_deactivate_another_company_offer(self):
        offer = InternshipOffer.objects.create(
            company=self.other_company,
            title="Private company offer",
            description="Description",
            domain="Software",
            location="Sfax",
            application_deadline=timezone.localdate() + timedelta(days=20),
            is_active=True,
        )
        self.client.force_login(self.company_user)
        self.assertEqual(
            self.client.get(
                reverse("companies:offer_edit", args=(offer.pk,)),
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.post(
                reverse("companies:offer_deactivate", args=(offer.pk,)),
            ).status_code,
            404,
        )
        offer.refresh_from_db()
        self.assertTrue(offer.is_active)

    def test_company_dashboard_statistics_are_database_backed_and_scoped(self):
        offer = InternshipOffer.objects.create(
            company=self.company,
            title="Published offer",
            description="Description",
            domain="Software",
            location="Tunis",
            application_deadline=timezone.localdate() + timedelta(days=20),
            is_active=True,
        )
        student_user = get_user_model().objects.create_user(
            email="applicant@student.test",
            password=self.password,
            role="student",
        )
        student = StudentProfile.objects.create(
            user=student_user,
            university="University",
            specialization="Computer Science",
            academic_year="2026",
        )
        InternshipApplication.objects.create(
            student=student,
            offer=offer,
            status=InternshipApplication.Status.ACCEPTED,
        )
        self.client.force_login(self.company_user)

        response = self.client.get(reverse("core:company_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["offer_counts"]["published"], 1)
        self.assertEqual(response.context["recruitment_counts"]["total"], 1)
        self.assertEqual(response.context["recruitment_counts"]["accepted"], 1)

    def test_company_offer_pages_require_company_role(self):
        student = get_user_model().objects.create_user(
            email="not-company@student.test",
            password=self.password,
            role="student",
        )
        self.client.force_login(student)
        self.assertEqual(
            self.client.get(reverse("companies:offer_list")).status_code,
            404,
        )
        self.assertEqual(
            self.client.post(
                reverse("companies:offer_create"),
                self.offer_data(),
            ).status_code,
            404,
        )
