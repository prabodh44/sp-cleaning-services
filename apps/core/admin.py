from django.contrib import admin

from .admin_mixins import SingletonAdminMixin
from .models import HeroSection, PageContent, SiteSettings, TrustBadge


@admin.register(SiteSettings)
class SiteSettingsAdmin(SingletonAdminMixin, admin.ModelAdmin):
    fieldsets = (
        ("Business Identity", {"fields": ("business_name", "tagline", "logo")}),
        ("Contact Details", {"fields": ("phone", "email", "address")}),
        ("Social Links", {"fields": ("facebook_url", "instagram_url")}),
        ("Footer", {"fields": ("footer_text",)}),
    )


@admin.register(HeroSection)
class HeroSectionAdmin(SingletonAdminMixin, admin.ModelAdmin):
    fieldsets = (
        (
            "Homepage Hero Banner",
            {
                "fields": (
                    "background_image",
                    "background_image_alt",
                    "intro_text",
                    "cta_text",
                )
            },
        ),
        ("Search Engine (SEO)", {"fields": ("meta_title", "meta_description")}),
    )


@admin.register(PageContent)
class PageContentAdmin(admin.ModelAdmin):
    # One row must exist per page (seeded by a data migration) -- clients can
    # edit each page's heading/intro/SEO text, but can't add a duplicate or
    # accidentally delete a page's content row (US-8.4).
    list_display = ("get_page_display", "heading")
    fieldsets = (
        (None, {"fields": ("page", "heading", "intro_text")}),
        ("Search Engine (SEO)", {"fields": ("meta_title", "meta_description")}),
    )
    readonly_fields = ("page",)

    @admin.display(description="Page")
    def get_page_display(self, obj):
        return obj.get_page_display()

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(TrustBadge)
class TrustBadgeAdmin(admin.ModelAdmin):
    list_display = ("title", "icon_class", "order")
    list_editable = ("order",)
    ordering = ("order",)
