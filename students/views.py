from django.contrib import messages
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.views import RoleRequiredMixin
from applications.models import InternshipApplication
from internships.models import InternshipOffer
from .forms import InternshipApplicationForm, StudentProfileForm
from .models import StudentProfile


class StudentProfileView(RoleRequiredMixin):
    allowed_roles = ("student",)

    def get(self, request):
        profile = getattr(request.user, "student_profile", None)
        if profile is None:
            profile = StudentProfile.objects.create(
                user=request.user,
                university="",
                specialization="",
                academic_year="",
            )
        return render(
            request,
            "students/profile_form.html",
            {"form": StudentProfileForm(instance=profile)},
        )

    def post(self, request):
        profile = getattr(request.user, "student_profile", None)
        if profile is None:
            profile = StudentProfile.objects.create(
                user=request.user,
                university="",
                specialization="",
                academic_year="",
            )
        form = StudentProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Student profile saved.")
            return redirect("students:profile_edit")
        return render(request, "students/profile_form.html", {"form": form})


class StudentCVDownloadView(RoleRequiredMixin):
    allowed_roles = ("student",)

    def get(self, request):
        profile = get_object_or_404(StudentProfile, user=request.user)
        if not profile.cv:
            raise Http404("No CV has been uploaded.")
        return FileResponse(
            profile.cv.open("rb"),
            as_attachment=True,
            filename=f"{request.user.pk}-cv.pdf",
            content_type="application/pdf",
        )


class InternshipOfferListView(RoleRequiredMixin):
    allowed_roles = ("student",)

    def get(self, request):
        offers = InternshipOffer.objects.filter(
            is_active=True,
            application_deadline__gte=timezone.localdate(),
            company__verification_status="verified",
        ).select_related("company", "department")
        query = request.GET.get("q", "").strip()
        company = request.GET.get("company", "").strip()
        domain = request.GET.get("domain", "").strip()
        location = request.GET.get("location", "").strip()
        offer_type = request.GET.get("type", "").strip()
        if query:
            offers = offers.filter(
                Q(title__icontains=query)
                | Q(description__icontains=query)
                | Q(requirements__icontains=query)
            )
        if company:
            offers = offers.filter(company__name__icontains=company)
        if domain:
            offers = offers.filter(domain__icontains=domain)
        if location:
            offers = offers.filter(location__icontains=location)
        if offer_type:
            offers = offers.filter(internship_type=offer_type)
        return render(
            request,
            "students/offer_list.html",
            {
                "offers": offers,
                "filters": {
                    "q": query,
                    "company": company,
                    "domain": domain,
                    "location": location,
                    "type": offer_type,
                },
                "offer_types": InternshipOffer.InternshipType.choices,
            },
        )


class InternshipOfferDetailView(RoleRequiredMixin):
    allowed_roles = ("student",)

    def get(self, request, pk):
        offer = get_object_or_404(
            InternshipOffer.objects.select_related("company", "department"),
            pk=pk,
            is_active=True,
            application_deadline__gte=timezone.localdate(),
            company__verification_status="verified",
        )
        already_applied = False
        if hasattr(request.user, "student_profile"):
            already_applied = InternshipApplication.objects.filter(
                student=request.user.student_profile,
                offer=offer,
            ).exists()
        return render(
            request,
            "students/offer_detail.html",
            {"offer": offer, "already_applied": already_applied},
        )


class InternshipApplicationCreateView(RoleRequiredMixin):
    allowed_roles = ("student",)

    def post(self, request, pk):
        offer = get_object_or_404(
            InternshipOffer.objects.select_related("company"),
            pk=pk,
        )
        if (
            not offer.is_active
            or offer.application_deadline < timezone.localdate()
            or not offer.company.is_verified
        ):
            messages.error(request, "This opportunity is no longer accepting applications.")
            return redirect("students:offer_detail", pk=offer.pk)

        profile, _ = StudentProfile.objects.get_or_create(
            user=request.user,
            defaults={"university": "", "specialization": "", "academic_year": ""},
        )
        form = InternshipApplicationForm(request.POST)
        if not form.is_valid():
            return render(
                request,
                "students/offer_detail.html",
                {"offer": offer, "form": form, "already_applied": False},
            )

        try:
            with transaction.atomic():
                locked_offer = InternshipOffer.objects.select_for_update().get(pk=offer.pk)
                if (
                    not locked_offer.is_active
                    or locked_offer.application_deadline < timezone.localdate()
                    or not locked_offer.company.is_verified
                ):
                    messages.error(request, "This opportunity is no longer accepting applications.")
                    return redirect("students:offer_detail", pk=offer.pk)
                accepted_count = locked_offer.applications.filter(
                    status=InternshipApplication.Status.ACCEPTED,
                ).count()
                if accepted_count >= locked_offer.available_positions:
                    messages.error(request, "All positions for this opportunity have been filled.")
                    return redirect("students:offer_detail", pk=offer.pk)
                application = form.save(commit=False)
                application.student = profile
                application.offer = locked_offer
                application.save()
        except IntegrityError:
            messages.error(request, "You have already applied for this opportunity.")
            return redirect("students:application_history")

        messages.success(request, "Your application was submitted successfully.")
        return redirect("students:application_history")


class StudentApplicationHistoryView(RoleRequiredMixin):
    allowed_roles = ("student",)

    def get(self, request):
        profile = getattr(request.user, "student_profile", None)
        applications = (
            InternshipApplication.objects.filter(student=profile)
            .select_related("offer", "offer__company")
            if profile
            else InternshipApplication.objects.none()
        )
        return render(
            request,
            "students/application_history.html",
            {"applications": applications},
        )


class StudentApplicationWithdrawView(RoleRequiredMixin):
    allowed_roles = ("student",)

    def post(self, request, pk):
        application = get_object_or_404(
            InternshipApplication.objects.select_related("student"),
            pk=pk,
            student__user=request.user,
        )
        if application.status not in {
            InternshipApplication.Status.PENDING,
            InternshipApplication.Status.UNDER_REVIEW,
        }:
            messages.error(request, "This application can no longer be withdrawn.")
            return redirect("students:application_history")
        application.status = InternshipApplication.Status.WITHDRAWN
        application.save(update_fields=("status", "updated_at"))
        messages.success(request, "Application withdrawn.")
        return redirect("students:application_history")
