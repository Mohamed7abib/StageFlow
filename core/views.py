from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import redirect, render
from django.utils import timezone

from accounts.views import RoleRequiredMixin
from applications.models import InternshipApplication
from internships.models import InternshipOffer
from supervision.models import Evaluation, Internship, InternshipReport, SupervisionAssignment


def home(request):
    if request.user.is_authenticated:
        return redirect("core:dashboard")
    return render(request, "core/home.html")


@login_required
def dashboard(request):
    role_routes = {
        "student": "core:student_dashboard",
        "company": "core:company_dashboard",
        "teacher": "core:teacher_dashboard",
        "admin": "core:admin_dashboard",
    }
    return redirect(role_routes.get(request.user.role, "core:home"))


class StudentDashboardView(RoleRequiredMixin):
    allowed_roles = ("student",)

    def get(self, request):
        profile = getattr(request.user, "student_profile", None)
        applications = (
            InternshipApplication.objects.filter(student=profile)
            if profile
            else InternshipApplication.objects.none()
        )
        counts = applications.aggregate(
            total=Count("id"),
            pending=Count("id", filter=Q(status=InternshipApplication.Status.PENDING)),
            under_review=Count(
                "id",
                filter=Q(status=InternshipApplication.Status.UNDER_REVIEW),
            ),
            accepted=Count("id", filter=Q(status=InternshipApplication.Status.ACCEPTED)),
            rejected=Count("id", filter=Q(status=InternshipApplication.Status.REJECTED)),
        )
        recommended_offers = InternshipOffer.objects.filter(
            is_active=True,
            application_deadline__gte=timezone.localdate(),
            company__verification_status="verified",
        ).select_related("company")
        if profile:
            recommended_offers = recommended_offers.exclude(applications__student=profile)
        recommended_offers = recommended_offers[:3]
        internships = (
            Internship.objects.filter(application__student=profile)
            .select_related("application__offer")
            .prefetch_related("supervision_assignments__teacher__user")
            if profile
            else Internship.objects.none()
        )
        return render(
            request,
            "core/student_dashboard.html",
            {
                "profile": profile,
                "application_counts": counts,
                "recent_applications": applications.select_related(
                    "offer",
                    "offer__company",
                )[:5],
                "recommended_offers": recommended_offers,
                "internships": internships[:3],
            },
        )


class CompanyDashboardView(RoleRequiredMixin):
    allowed_roles = ("company",)

    def get(self, request):
        profile = getattr(request.user, "company_profile", None)
        if profile:
            applications = InternshipApplication.objects.filter(
                offer__company=profile,
            )
            recruitment_counts = applications.aggregate(
                total=Count("id"),
                pending=Count("id", filter=Q(status=InternshipApplication.Status.PENDING)),
                under_review=Count(
                    "id",
                    filter=Q(status=InternshipApplication.Status.UNDER_REVIEW),
                ),
                accepted=Count(
                    "id",
                    filter=Q(status=InternshipApplication.Status.ACCEPTED),
                ),
            )
            offer_counts = profile.internship_offers.aggregate(
                total=Count("id"),
                published=Count("id", filter=Q(is_active=True)),
            )
            recent_applications = applications.select_related(
                "student",
                "offer",
            )[:5]
        else:
            recruitment_counts = {"total": 0, "pending": 0, "under_review": 0, "accepted": 0}
            offer_counts = {"total": 0, "published": 0}
            recent_applications = InternshipApplication.objects.none()
        return render(
            request,
            "core/company_dashboard.html",
            {
                "profile": profile,
                "recruitment_counts": recruitment_counts,
                "offer_counts": offer_counts,
                "recent_applications": recent_applications,
            },
        )


class TeacherDashboardView(RoleRequiredMixin):
    allowed_roles = ("teacher",)

    def get(self, request):
        profile = getattr(request.user, "teacher_profile", None)
        assignments = (
            SupervisionAssignment.objects.filter(
                teacher=profile,
                is_active=True,
            )
            if profile
            else SupervisionAssignment.objects.none()
        )
        report_query = InternshipReport.objects.filter(
            internship__supervision_assignments__teacher=profile,
            internship__supervision_assignments__is_active=True,
        ) if profile else InternshipReport.objects.none()
        evaluation_query = Evaluation.objects.filter(evaluator=profile) if profile else Evaluation.objects.none()
        teacher_stats = {
            "assigned_students": assignments.values(
                "internship__application__student_id",
            ).distinct().count(),
            "active_internships": assignments.filter(
                internship__status=Internship.Status.ACTIVE,
            ).values("internship_id").distinct().count(),
            "reports_awaiting_review": report_query.filter(
                status=InternshipReport.Status.PENDING,
            ).distinct().count(),
            "completed_evaluations": evaluation_query.count(),
        }
        return render(
            request,
            "core/teacher_dashboard.html",
            {
                "profile": profile,
                "teacher_stats": teacher_stats,
                "recent_reports": report_query.select_related(
                    "internship__application__student__user",
                    "internship__application__offer",
                ).distinct()[:5],
            },
        )


class AdminDashboardView(RoleRequiredMixin):
    allowed_roles = ("admin",)

    def get(self, request):
        return render(request, "core/admin_dashboard.html")
