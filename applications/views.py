from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404

from accounts.views import RoleRequiredMixin
from .models import ApplicationDocument


class ApplicationDocumentDownloadView(RoleRequiredMixin):
    allowed_roles = ("student", "company", "admin")

    def get(self, request, pk):
        document = get_object_or_404(
            ApplicationDocument.objects.select_related(
                "application__student__user",
                "application__offer__company__user",
            ),
            pk=pk,
        )
        application = document.application
        allowed = (
            request.user.role == "student"
            and application.student.user_id == request.user.pk
        ) or (
            request.user.role == "company"
            and application.offer.company.user_id == request.user.pk
        ) or (
            request.user.role == "admin"
            and request.user.is_staff
            and request.user.is_superuser
        )
        if not allowed:
            raise Http404
        return FileResponse(
            document.file.open("rb"),
            as_attachment=True,
            filename=document.title,
            content_type="application/pdf",
        )
