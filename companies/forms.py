from django import forms

from internships.models import InternshipOffer
from .models import CompanyProfile


class CompanyProfileForm(forms.ModelForm):
    class Meta:
        model = CompanyProfile
        fields = (
            "name",
            "industry",
            "description",
            "location",
            "website",
            "contact_email",
            "contact_phone",
        )
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class InternshipOfferForm(forms.ModelForm):
    class Meta:
        model = InternshipOffer
        fields = (
            "department",
            "title",
            "description",
            "requirements",
            "domain",
            "location",
            "internship_type",
            "application_deadline",
            "start_date",
            "end_date",
            "available_positions",
            "is_active",
        )
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
            "requirements": forms.Textarea(attrs={"rows": 4}),
            "application_deadline": forms.DateInput(attrs={"type": "date"}),
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, company, **kwargs):
        self.company = company
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
        if not company.is_verified:
            self.fields["is_active"].help_text = (
                "Your company must be verified before an offer can be published."
            )

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("is_active") and not self.company.is_verified:
            self.add_error(
                "is_active",
                "Only verified companies can publish internship offers.",
            )
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")
        if start_date and end_date and end_date < start_date:
            self.add_error("end_date", "The end date must be after the start date.")
        return cleaned_data
