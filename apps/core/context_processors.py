"""
Context processors run on every request and inject extra variables into every
template's context automatically. This is how the header/footer (which live
in templates/includes/, shared by every page) get access to the business's
phone number, email, logo, etc. without every single view needing to fetch
and pass `SiteSettings` manually.

Registered in config/settings.py under TEMPLATES -> OPTIONS -> context_processors.
"""

from .models import SiteSettings


def site_settings(request):
    """Add `site_settings` (a SiteSettings instance) to every template context."""
    return {"site_settings": SiteSettings.load()}
