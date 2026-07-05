"""View for the Service Areas page (Epic 4)."""

from django.shortcuts import render

from apps.core.models import PageContent

from .models import Region, Suburb


def service_area_list(request):
    """Suburbs grouped by region (US-4.1, US-4.2)."""
    page = PageContent.get(
        PageContent.SERVICE_AREAS,
        default_heading="Areas We Service",
        default_intro="We proudly service the following suburbs and surrounding areas.",
    )
    regions = Region.objects.prefetch_related("suburbs")
    unassigned_suburbs = Suburb.objects.filter(region__isnull=True)
    context = {
        "page": page,
        "regions": regions,
        "unassigned_suburbs": unassigned_suburbs,
    }
    return render(request, "service_areas/service_area_list.html", context)
