"""View for the Services page (Epic 3)."""

from django.shortcuts import render

from apps.core.models import PageContent

from .models import ServiceCategory, SubService


def service_list(request):
    """All 7 categories with their sub-services (US-3.1, US-3.2, US-3.3)."""
    page = PageContent.get(
        PageContent.SERVICES,
        default_heading="Our Services",
        default_intro="Browse our full range of cleaning services below.",
    )
    context = {
        "page": page,
        "service_categories": ServiceCategory.objects.prefetch_related("sub_services"),
        # Shown in a dedicated "Add-on Services" strip near the top of the
        # page so specialised add-ons are visible even to a visitor who
        # doesn't scroll all the way to the Specialised category (US-3.4).
        "addon_services": SubService.objects.filter(is_addon=True).select_related("category"),
    }
    return render(request, "services/service_list.html", context)
