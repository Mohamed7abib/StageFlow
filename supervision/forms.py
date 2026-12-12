from django import forms
from django.core.exceptions import ValidationError

from .models import Evaluation, InternshipReport, TeacherProfile


class TeacherProfileForm(forms.ModelForm):
    class Meta:
        model = TeacherProfile
        fields = ("department", "specialization", "phone", "office")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class InternshipReportForm(forms.ModelForm):
    class Meta:
        model = InternshipReport
        fields = ("title", "summary", "file")
        widgets = {
            "summary": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
        self.fields["file"].widget.attrs.update({"accept": ".pdf,application/pdf"})


class ReportReviewForm(forms.Form):
    status = forms.ChoiceField(
        choices=(
            (InternshipReport.Status.APPROVED, "Approve"),
            (InternshipReport.Status.REVISION, "Request corrections"),
        ),
    )
    feedback = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"rows": 4, "class": "form-control"}),
    )

    def clean(self):
        cleaned_data = super().clean()
        if (
            cleaned_data.get("status") == InternshipReport.Status.REVISION
            and not cleaned_data.get("feedback", "").strip()
        ):
            raise ValidationError("Provide feedback when requesting corrections.")
        return cleaned_data


class EvaluationForm(forms.ModelForm):
    class Meta:
        model = Evaluation
        fields = ("score", "strengths", "improvements", "comments")
        widgets = {
            "score": forms.NumberInput(attrs={"min": 0, "max": 100, "step": "0.01"}),
            "strengths": forms.Textarea(attrs={"rows": 4}),
            "improvements": forms.Textarea(attrs={"rows": 4}),
            "comments": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
