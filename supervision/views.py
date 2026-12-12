from django.contrib import messages
from django.db import transaction
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.views import RoleRequiredMixin
from notifications.services import create_notification
from students.models import StudentProfile
from .forms import (
    EvaluationForm,
    InternshipReportForm,
    ReportReviewForm,
    TeacherProfileForm,
)
from .models import (
    Evaluation,
    Internship,
    InternshipReport,
    SupervisionAssignment,
    TeacherProfile,
)


class TeacherProfileView(RoleRequiredMixin):
    allowed_roles = ("teacher",)

    def get(self, request):
        profile = getattr(request.user, "teacher_profile", None)
        if profile is None:
            profile = TeacherProfile.objects.create(
                user=request.user,
                employee_number=f"T-{request.user.pk}",
            )
        return render(
            request,
            "supervision/profile_form.html",
            {"form": TeacherProfileForm(instance=profile)},
        )

    def post(self, request):
        profile = getattr(request.user, "teacher_profile", None)
        if profile is None:
            profile = TeacherProfile.objects.create(
                user=request.user,
                employee_number=f"T-{request.user.pk}",
            )
        form = TeacherProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Teacher profile saved.")
            return redirect("supervision:profile_edit")
        return render(request, "supervision/profile_form.html", {"form": form})


class StudentInternshipListView(RoleRequiredMixin):
    allowed_roles = ("student",)

    def get(self, request):
        internships = Internship.objects.filter(
            application__student__user=request.user,
        ).select_related(
            "application__offer__company",
        ).prefetch_related(
            "supervision_assignments__teacher__user",
            "reports",
            "evaluations__evaluator__user",
        )
        return render(
            request,
            "students/internship_list.html",
            {"internships": internships},
        )


class StudentReportCreateView(RoleRequiredMixin):
    allowed_roles = ("student",)

    def get_internship(self, request, pk):
        return get_object_or_404(
            Internship.objects.select_related("application__offer"),
            pk=pk,
            application__student__user=request.user,
        )

    def get(self, request, pk):
        internship = self.get_internship(request, pk)
        return render(
            request,
            "students/report_form.html",
            {"internship": internship, "form": InternshipReportForm()},
        )

    def post(self, request, pk):
        internship = self.get_internship(request, pk)
        form = InternshipReportForm(request.POST, request.FILES)
        if form.is_valid():
            report = form.save(commit=False)
            report.internship = internship
            report.save()
            for assignment in internship.supervision_assignments.filter(
                is_active=True,
            ).select_related("teacher__user"):
                create_notification(
                    recipient=assignment.teacher.user,
                    title="Internship report submitted",
                    message=f"A report for {internship.application.offer.title} is awaiting review.",
                    related_object=report,
                )
            messages.success(request, "Your report was submitted for review.")
            return redirect("supervision:student_internships")
        return render(
            request,
            "students/report_form.html",
            {"internship": internship, "form": form},
        )


class InternshipReportDownloadView(RoleRequiredMixin):
    allowed_roles = ("student", "teacher")

    def get(self, request, pk):
        report = get_object_or_404(
            InternshipReport.objects.select_related(
                "internship__application__student__user",
            ),
            pk=pk,
        )
        if request.user.role == "student":
            allowed = report.internship.application.student.user_id == request.user.pk
        else:
            allowed = SupervisionAssignment.objects.filter(
                internship=report.internship,
                teacher__user=request.user,
                is_active=True,
            ).exists()
        if not allowed:
            raise Http404
        return FileResponse(
            report.file.open("rb"),
            as_attachment=True,
            filename=report.file.name.rsplit("/", 1)[-1],
            content_type="application/pdf",
        )


class TeacherAssignedStudentsView(RoleRequiredMixin):
    allowed_roles = ("teacher",)

    def get(self, request):
        assignments = SupervisionAssignment.objects.filter(
            teacher__user=request.user,
            is_active=True,
        ).select_related(
            "internship__application__student__user",
            "internship__application__offer",
        ).order_by("internship__application__student__user__last_name")
        return render(
            request,
            "supervision/assigned_students.html",
            {"assignments": assignments},
        )


class TeacherStudentDetailView(RoleRequiredMixin):
    allowed_roles = ("teacher",)

    def get(self, request, student_pk):
        assignments = SupervisionAssignment.objects.filter(
            teacher__user=request.user,
            is_active=True,
            internship__application__student_id=student_pk,
        ).select_related(
            "internship__application__offer__company",
        ).prefetch_related("internship__reports", "internship__evaluations")
        if not assignments.exists():
            raise Http404
        student = get_object_or_404(StudentProfile, pk=student_pk)
        return render(
            request,
            "supervision/student_detail.html",
            {"student": student, "assignments": assignments},
        )


class TeacherReportReviewView(RoleRequiredMixin):
    allowed_roles = ("teacher",)

    def get_report(self, request, pk, *, for_update=False):
        reports = InternshipReport.objects.select_related(
            "internship__application__student__user",
            "internship__application__offer",
        )
        if for_update:
            reports = reports.select_for_update()
        return get_object_or_404(
            reports,
            pk=pk,
            internship__supervision_assignments__teacher__user=request.user,
            internship__supervision_assignments__is_active=True,
        )

    def get(self, request, pk):
        report = self.get_report(request, pk)
        return render(
            request,
            "supervision/report_review.html",
            {"report": report, "form": ReportReviewForm()},
        )

    def post(self, request, pk):
        report = self.get_report(request, pk)
        form = ReportReviewForm(request.POST)
        if not form.is_valid():
            return render(
                request,
                "supervision/report_review.html",
                {"report": report, "form": form},
            )
        with transaction.atomic():
            report = self.get_report(request, pk, for_update=True)
            if report.status != InternshipReport.Status.PENDING:
                messages.error(request, "This report has already been reviewed.")
                return redirect("supervision:report_review", pk=report.pk)
            teacher = get_object_or_404(TeacherProfile, user=request.user)
            report.status = form.cleaned_data["status"]
            report.feedback = form.cleaned_data["feedback"].strip()
            report.reviewed_by = teacher
            report.reviewed_at = timezone.now()
            report.save(
                update_fields=("status", "feedback", "reviewed_by", "reviewed_at"),
            )
            create_notification(
                recipient=report.internship.application.student.user,
                title="Internship report feedback",
                message=(
                    f"Your report '{report.title}' was "
                    f"{report.get_status_display().lower()}."
                ),
                related_object=report,
            )
        messages.success(request, "Report review saved.")
        return redirect("supervision:report_review", pk=report.pk)


class TeacherEvaluationView(RoleRequiredMixin):
    allowed_roles = ("teacher",)

    def get_internship(self, request, pk):
        return get_object_or_404(
            Internship.objects.select_related(
                "application__student__user",
                "application__offer",
            ),
            pk=pk,
            supervision_assignments__teacher__user=request.user,
            supervision_assignments__is_active=True,
        )

    def get(self, request, pk):
        internship = self.get_internship(request, pk)
        teacher = get_object_or_404(TeacherProfile, user=request.user)
        evaluation = Evaluation.objects.filter(
            internship=internship,
            evaluator=teacher,
        ).first()
        return render(
            request,
            "supervision/evaluation_form.html",
            {
                "internship": internship,
                "form": EvaluationForm(instance=evaluation),
                "evaluation": evaluation,
            },
        )

    def post(self, request, pk):
        internship = self.get_internship(request, pk)
        teacher = get_object_or_404(TeacherProfile, user=request.user)
        evaluation = Evaluation.objects.filter(
            internship=internship,
            evaluator=teacher,
        ).first()
        form = EvaluationForm(request.POST, instance=evaluation)
        if form.is_valid():
            item = form.save(commit=False)
            item.internship = internship
            item.evaluator = teacher
            item.save()
            create_notification(
                recipient=internship.application.student.user,
                title="Internship evaluation completed",
                message=f"Your supervisor completed an evaluation for {internship.application.offer.title}.",
                related_object=item,
            )
            messages.success(request, "Evaluation saved.")
            return redirect("supervision:student_detail", student_pk=internship.application.student_id)
        return render(
            request,
            "supervision/evaluation_form.html",
            {"internship": internship, "form": form, "evaluation": evaluation},
        )
