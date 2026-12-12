from django.contrib import messages
from django.db.models import Count, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from accounts.views import RoleRequiredMixin
from internships.models import InternshipOffer
from .forms import CompanyProfileForm, InternshipOfferForm
from .models import CompanyProfile


class CompanyProfileView(RoleRequiredMixin):
    allowed_roles = ("company",)

    def get(self, request):
        profile, _ = CompanyProfile.objects.get_or_create(
            user=request.user,
            defaults={
                "name": "",
                "industry": "",
                "location": "",
            },
        )
        return render(
            request,
            "companies/profile_form.html",
            {"form": CompanyProfileForm(instance=profile), "profile": profile},
        )

    def post(self, request):
        profile, _ = CompanyProfile.objects.get_or_create(
            user=request.user,
            defaults={
                "name": "",
                "industry": "",
                "location": "",
            },
        )
        form = CompanyProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Company profile saved.")
            return redirect("companies:profile_edit")
        return render(
            request,
            "companies/profile_form.html",
            {"form": form, "profile": profile},
        )


class CompanyOfferListView(RoleRequiredMixin):
    allowed_roles = ("company",)

    def get(self, request):
        company = self.get_company(request)
        offers = company.internship_offers.annotate(
            applicant_count=Count("applications"),
        )
        return render(
            request,
            "companies/offer_list.html",
            {"company": company, "offers": offers},
        )

    @staticmethod
    def get_company(request):
        try:
            return request.user.company_profile
        except CompanyProfile.DoesNotExist as exc:
            raise Http404("Company profile not found.") from exc


class CompanyOfferCreateView(RoleRequiredMixin):
    allowed_roles = ("company",)
    template_name = "companies/offer_form.html"

    def get(self, request):
        company = CompanyOfferListView.get_company(request)
        return render(
            request,
            self.template_name,
            {"form": InternshipOfferForm(company=company), "company": company},
        )

    def post(self, request):
        company = CompanyOfferListView.get_company(request)
        form = InternshipOfferForm(request.POST, company=company)
        if form.is_valid():
            offer = form.save(commit=False)
            offer.company = company
            offer.save()
            messages.success(request, "Internship offer saved.")
            return redirect("companies:offer_list")
        return render(
            request,
            self.template_name,
            {"form": form, "company": company},
        )


class CompanyOfferUpdateView(RoleRequiredMixin):
    allowed_roles = ("company",)
    template_name = "companies/offer_form.html"

    def get_object(self, request, pk):
        company = CompanyOfferListView.get_company(request)
        return get_object_or_404(InternshipOffer, pk=pk, company=company)

    def get(self, request, pk):
        offer = self.get_object(request, pk)
        return render(
            request,
            self.template_name,
            {
                "form": InternshipOfferForm(instance=offer, company=offer.company),
                "company": offer.company,
                "offer": offer,
            },
        )

    def post(self, request, pk):
        offer = self.get_object(request, pk)
        form = InternshipOfferForm(
            request.POST,
            instance=offer,
            company=offer.company,
        )
        if form.is_valid():
            form.save()
            messages.success(request, "Internship offer updated.")
            return redirect("companies:offer_list")
        return render(
            request,
            self.template_name,
            {"form": form, "company": offer.company, "offer": offer},
        )


class CompanyOfferDeactivateView(RoleRequiredMixin):
    allowed_roles = ("company",)

    def post(self, request, pk):
        company = CompanyOfferListView.get_company(request)
        offer = get_object_or_404(InternshipOffer, pk=pk, company=company)
        if offer.is_active:
            offer.is_active = False
            offer.save(update_fields=("is_active", "updated_at"))
            messages.success(request, "Internship offer deactivated.")
        else:
            messages.info(request, "This offer is already inactive.")
        return redirect("companies:offer_list")
