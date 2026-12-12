from django import forms
from django.core.exceptions import ValidationError

from students.models import validate_pdf
from .models import InternshipApplication


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


def validate_application_pdf(uploaded_file):
    try:
        validate_pdf(uploaded_file)
    except ValidationError as exc:
        raise ValidationError(
            [message.replace("CV", "supporting document") for message in exc.messages]
        ) from exc


class MultipleFileField(forms.FileField):
    widget = MultipleFileInput

    def clean(self, data, initial=None):
        clean_one = super().clean
        if isinstance(data, (list, tuple)):
            return [clean_one(item, initial) for item in data]
        if data:
            return [clean_one(data, initial)]
        return []


class ApplicationSubmissionForm(forms.ModelForm):
    documents = MultipleFileField(
        required=False,
        validators=[validate_application_pdf],
        help_text="Optional PDF documents, up to 5 MB each.",
    )

    class Meta:
        model = InternshipApplication
        fields = ("cover_message",)
        widgets = {
            "cover_message": forms.Textarea(
                attrs={
                    "rows": 5,
                    "class": "form-control",
                    "placeholder": "Tell the company why you are interested in this opportunity.",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["documents"].widget.attrs.update(
            {"class": "form-control", "accept": ".pdf,application/pdf"}
        )

    def clean_documents(self):
        documents = self.cleaned_data.get("documents", [])
        if len(documents) > 5:
            raise ValidationError("You may upload no more than 5 supporting documents.")
        return documents


class ApplicationStatusForm(forms.Form):
    status = forms.ChoiceField(
        choices=(
            (
                InternshipApplication.Status.UNDER_REVIEW,
                InternshipApplication.Status.UNDER_REVIEW.label,
            ),
            (
                InternshipApplication.Status.ACCEPTED,
                InternshipApplication.Status.ACCEPTED.label,
            ),
            (
                InternshipApplication.Status.REJECTED,
                InternshipApplication.Status.REJECTED.label,
            ),
        ),
    )
