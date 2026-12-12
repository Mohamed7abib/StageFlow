from django import forms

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
