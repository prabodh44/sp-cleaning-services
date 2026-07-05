"""
Views for the Home and About pages (Epic 1 and Epic 2).

Both views are intentionally simple "fetch the CMS content and render it"
functions -- all of the editable content lives in the database (via
PageContent, HeroSection, SiteSettings, TrustBadge and, for the homepage
service cards, apps.services.ServiceCategory) so a non-technical client can
change everything shown here from the Django admin without touching code.
"""

from django.shortcuts import render

from apps.services.models import ServiceCategory

from .models import HeroSection, PageContent, TrustBadge


def home(request):
    """Homepage: hero banner, service category summary, trust badges (Epic 1)."""
    page = PageContent.get(
        PageContent.HOME,
        default_heading="Our Services",
        default_intro="A full range of professional cleaning solutions for every space.",
    )
    context = {
        "hero": HeroSection.load(),
        "page": page,
        "service_categories": ServiceCategory.objects.prefetch_related("sub_services"),
        "trust_badges": TrustBadge.objects.all(),
    }
    return render(request, "core/home.html", context)


def about(request):
    """About Us page: company story/values + trust points (Epic 2)."""
    page = PageContent.get(
        PageContent.ABOUT,
        default_heading="About SP Facilities Management",
        default_intro=(
            "Tell your customers your story here: how the business started, what you "
            "stand for, and why customers choose you. Edit this from the Django admin "
            "under Site Content & Settings -> Page Content -> About Us."
        ),
    )
    context = {
        "page": page,
        # Re-used from the homepage so "insured / eco-friendly / experienced"
        # trust points (US-2.2) don't need a second, duplicate content model.
        "trust_badges": TrustBadge.objects.all(),
    }
    return render(request, "core/about.html", context)
