from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from internships.models import InternshipOffer
from notifications.services import create_notification
from .models import ApplicationDocument, InternshipApplication


def submit_application(*, student, offer_id, cover_message, documents=()):
    try:
        with transaction.atomic():
            offer = InternshipOffer.objects.select_for_update().select_related(
                "company",
                "company__user",
            ).get(pk=offer_id)
            if (
                not offer.is_active
                or offer.application_deadline < timezone.localdate()
                or not offer.company.is_verified
            ):
                raise ValidationError("This opportunity is no longer accepting applications.")
            accepted_count = offer.applications.filter(
                status=InternshipApplication.Status.ACCEPTED,
            ).count()
            if accepted_count >= offer.available_positions:
                raise ValidationError("All positions for this opportunity have been filled.")

            application = InternshipApplication.objects.create(
                student=student,
                offer=offer,
                cover_message=cover_message,
            )
            for uploaded_file in documents:
                ApplicationDocument.objects.create(
                    application=application,
                    title=uploaded_file.name,
                    file=uploaded_file,
                )
            create_notification(
                recipient=offer.company.user,
                title="New internship application",
                message=f"{student.user.get_full_name() or student.user.email} applied for {offer.title}.",
                related_object=application,
            )
            return application
    except IntegrityError as exc:
        raise ValidationError("You have already applied for this opportunity.") from exc


def transition_application(*, application_id, actor, new_status):
    valid_statuses = {status for status, _ in InternshipApplication.Status.choices}
    if new_status not in valid_statuses:
        raise ValidationError("Invalid application status.")

    with transaction.atomic():
        application = InternshipApplication.objects.select_for_update().select_related(
            "student__user",
            "offer__company__user",
        ).get(pk=application_id)
        current_status = application.status

        if actor.role == "student":
            if application.student.user_id != actor.pk:
                raise PermissionDenied("You may only change your own application.")
            allowed = {
                InternshipApplication.Status.PENDING,
                InternshipApplication.Status.UNDER_REVIEW,
            }
            if new_status != InternshipApplication.Status.WITHDRAWN or current_status not in allowed:
                raise ValidationError("This application cannot be withdrawn in its current state.")
            recipient = application.offer.company.user
            title = "Application withdrawn"
            message = f"The applicant withdrew their application for {application.offer.title}."
        elif actor.role == "company":
            if application.offer.company.user_id != actor.pk:
                raise PermissionDenied("You may only manage applications for your offers.")
            allowed_transitions = {
                InternshipApplication.Status.PENDING: {
                    InternshipApplication.Status.UNDER_REVIEW,
                    InternshipApplication.Status.ACCEPTED,
                    InternshipApplication.Status.REJECTED,
                },
                InternshipApplication.Status.UNDER_REVIEW: {
                    InternshipApplication.Status.ACCEPTED,
                    InternshipApplication.Status.REJECTED,
                },
            }
            if new_status not in allowed_transitions.get(current_status, set()):
                raise ValidationError("This application status transition is not permitted.")
            recipient = application.student.user
            title = "Application status updated"
            message = f"Your application for {application.offer.title} is now {application.get_status_display().lower()}."
        elif actor.is_staff and actor.is_superuser:
            admin_transitions = {
                InternshipApplication.Status.PENDING: {
                    InternshipApplication.Status.ACCEPTED,
                    InternshipApplication.Status.REJECTED,
                },
                InternshipApplication.Status.UNDER_REVIEW: {
                    InternshipApplication.Status.ACCEPTED,
                    InternshipApplication.Status.REJECTED,
                },
            }
            if new_status not in admin_transitions.get(current_status, set()):
                raise ValidationError("This application status transition is not permitted.")
            recipient = application.student.user
            title = "Application status updated"
            message = f"An administrator updated your application for {application.offer.title}."
        else:
            raise PermissionDenied("You are not allowed to manage applications.")

        if new_status == InternshipApplication.Status.ACCEPTED:
            offer = InternshipOffer.objects.select_for_update().get(pk=application.offer_id)
            accepted_count = offer.applications.filter(
                status=InternshipApplication.Status.ACCEPTED,
            ).exclude(pk=application.pk).count()
            if accepted_count >= offer.available_positions:
                raise ValidationError("All positions for this opportunity have been filled.")

        application.status = new_status
        application.save(update_fields=("status", "updated_at"))
        if new_status == InternshipApplication.Status.ACCEPTED:
            from supervision.models import Internship

            Internship.objects.get_or_create(
                application=application,
                defaults={
                    "start_date": application.offer.start_date,
                    "end_date": application.offer.end_date,
                },
            )
        create_notification(
            recipient=recipient,
            title=title,
            message=message,
            related_object=application,
        )
        return application
