"""View for the Our Work gallery page (Epic 5)."""

from django.shortcuts import render

from apps.core.models import PageContent

from .models import GalleryImage


def gallery(request):
    """Photo gallery of completed jobs (US-5.1)."""
    page = PageContent.get(
        PageContent.GALLERY,
        default_heading="Our Work",
        default_intro="A look at some of our recent jobs.",
    )
    context = {
        "page": page,
        "images": GalleryImage.objects.select_related("category"),
    }
    return render(request, "gallery/gallery.html", context)
