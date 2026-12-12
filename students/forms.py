from django import forms

from .models import StudentProfile


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = (
            "university",
            "department",
            "specialization",
            "academic_year",
            "skills",
            "professional_summary",
            "phone",
            "cv",
        )
        widgets = {
            "skills": forms.Textarea(attrs={"rows": 3}),
            "professional_summary": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
