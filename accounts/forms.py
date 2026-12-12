from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.password_validation import validate_password
from django.db import transaction

from companies.models import CompanyProfile
from .models import User


class EmailAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(label="Email address")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({"class": "form-control", "autocomplete": "email"})


class BaseRegistrationForm(forms.ModelForm):
    password1 = forms.CharField(
        label="Password",
        widget=forms.PasswordInput,
        help_text="Use at least 12 characters and avoid easily guessed words.",
    )
    password2 = forms.CharField(label="Confirm password", widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account already exists with this email.")
        return email

    def clean_password1(self):
        password = self.cleaned_data.get("password1")
        validate_password(password)
        return password

    def clean(self):
        cleaned = super().clean()
        password1 = cleaned.get("password1")
        password2 = cleaned.get("password2")
        if password1 and password2 and password1 != password2:
            self.add_error("password2", "The two password fields do not match.")
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user


class StudentRegistrationForm(BaseRegistrationForm):
    def save(self, commit=True):
        user = super().save(commit=commit)
        user.role = User.Role.STUDENT
        if commit:
            user.save(update_fields=["role"])
        return user


class CompanyRegistrationForm(BaseRegistrationForm):
    company_name = forms.CharField(max_length=200)
    industry = forms.CharField(max_length=120)
    location = forms.CharField(max_length=150)
    website = forms.URLField(required=False)

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.COMPANY
        if commit:
            user.save()
            CompanyProfile.objects.create(
                user=user,
                name=self.cleaned_data["company_name"],
                industry=self.cleaned_data["industry"],
                location=self.cleaned_data["location"],
                website=self.cleaned_data["website"],
                contact_email=user.email,
                verification_status=CompanyProfile.VerificationStatus.PENDING,
            )
        return user


class AccountDetailsForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("This email is already in use.")
        return email
