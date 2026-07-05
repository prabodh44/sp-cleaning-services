"""
Root URL configuration.

Each app owns one section of the site and is mounted at a clean, readable
path. Every app's urls.py uses an `app_name` namespace (e.g. "quotes:contact")
so templates never have to worry about URL name collisions between apps.
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

# Branding for the Django admin so it's obviously "this business's" admin
# area rather than a generic Django install (US-7.1).
admin.site.site_header = "SP Facilities Management Admin"
admin.site.site_title = "SP Facilities Management Admin"
admin.site.index_title = "Website Content Management"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("apps.core.urls")),
    path("services/", include("apps.services.urls")),
    path("service-areas/", include("apps.service_areas.urls")),
    path("gallery/", include("apps.gallery.urls")),
    path("contact/", include("apps.quotes.urls")),
]

if settings.DEBUG:
    # Serve user-uploaded media (logo, hero photo, gallery photos) locally in
    # development. In production this is handled by the web server / a
    # storage service instead (see README.md).
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
