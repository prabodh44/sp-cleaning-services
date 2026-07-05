"""
Models for site-wide settings and the simple, editable text content that
appears on every page (Epic 7: Full CMS).

Four kinds of content live here:

    SiteSettings  - one row. Business name, tagline, logo, phone, email,
                    address, socials, footer text. Used in the header/footer
                    on every page (US-1.4, US-6.4, US-7.6) via a context
                    processor so no view needs to fetch it manually.

    HeroSection   - one row. The homepage hero banner image/CTA (US-1.1).
                    Kept separate from SiteSettings because it's specific to
                    the homepage and holds an image, not just short text.

    PageContent   - one row per page (home/about/services/service-areas/
                    gallery/contact). A heading + intro paragraph + SEO
                    fields the client can edit for each page without a
                    developer (US-7.2, US-8.3).

    TrustBadge    - many rows. The small "Professional / Eco-Friendly /
                    Fully Insured / ..." badges shown on the homepage
                    (US-1.3).
"""

from django.db import models

from .model_mixins import SEOFields, SingletonModel


class SiteSettings(SingletonModel):
    """Business-wide details reused in the header, footer and Contact page.

    Editing this once (US-7.6) updates the phone number/email/address
    everywhere it appears on the site, instead of the client having to hunt
    through every page template.
    """

    business_name = models.CharField(
        max_length=100,
        default="SP Cleaning Services",
        help_text="Shown in the header, footer, and browser tab title.",
    )
    tagline = models.CharField(
        max_length=150,
        default="Clean Spaces. Better Places.",
        help_text="Short slogan shown under the logo on the homepage hero (US-1.1).",
    )
    logo = models.ImageField(
        upload_to="site/",
        blank=True,
        null=True,
        help_text="Displayed in the header. Recommended: transparent PNG, roughly 300x100px.",
    )

    # --- Contact details (US-1.4, US-6.4, US-6.5) -----------------------
    phone = models.CharField(
        max_length=30,
        default="1300 000 000",
        help_text="Displayed sitewide and used for the click-to-call button on mobile.",
    )
    email = models.EmailField(
        default="info@spcleaningservices.com.au",
        help_text="Displayed sitewide and used for the click-to-email button, and as the "
        "reply-to address on quote notification emails.",
    )
    address = models.CharField(
        max_length=255,
        blank=True,
        default="Sydney, NSW, Australia",
        help_text="Physical or service address shown on the Contact page.",
    )

    # --- Socials (optional) ----------------------------------------------
    facebook_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)

    footer_text = models.CharField(
        max_length=255,
        blank=True,
        default="Professional, eco-friendly cleaning you can trust.",
        help_text="Short line shown in the footer, above the copyright notice.",
    )

    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"

    def __str__(self):
        return self.business_name


class HeroSection(SingletonModel, SEOFields):
    """The homepage hero banner content (US-1.1)."""

    background_image = models.ImageField(
        upload_to="hero/",
        blank=True,
        null=True,
        help_text="Full-width background photo for the homepage banner. "
        "Recommended: a bright, wide photo at least 1600px wide. "
        "If left blank, a plain colour background is used instead.",
    )
    background_image_alt = models.CharField(
        max_length=200,
        blank=True,
        default="A freshly cleaned, bright interior space",
        help_text="Describes the hero photo for screen readers and SEO (accessibility).",
    )
    intro_text = models.TextField(
        blank=True,
        default="Trusted residential, commercial and industrial cleaning services.",
        help_text="One short sentence shown under the tagline on the homepage.",
    )
    cta_text = models.CharField(
        max_length=40,
        default="Get a Free Quote",
        help_text="Text on the hero's call-to-action button. It always links to the quote form.",
    )

    class Meta:
        verbose_name = "Homepage Hero Banner"
        verbose_name_plural = "Homepage Hero Banner"

    def __str__(self):
        return "Homepage Hero Banner"


class PageContent(SEOFields):
    """
    Editable heading/intro copy + SEO metadata for one specific page.

    Unlike SiteSettings/HeroSection there are several rows here (one per
    page), so it does NOT use SingletonModel. Instead, the number of rows is
    restricted to exactly one per page via the `page` OneToOne-style unique
    field, and the admin (see admin.py) disables adding/deleting rows so a
    non-technical client can't end up with duplicate or missing pages
    (US-8.4: prevent accidentally breaking the layout).
    """

    HOME = "home"
    ABOUT = "about"
    SERVICES = "services"
    SERVICE_AREAS = "service_areas"
    GALLERY = "gallery"
    CONTACT = "contact"

    PAGE_CHOICES = [
        (HOME, "Home"),
        (ABOUT, "About Us"),
        (SERVICES, "Services"),
        (SERVICE_AREAS, "Service Areas"),
        (GALLERY, "Our Work (Gallery)"),
        (CONTACT, "Contact & Free Quote"),
    ]

    page = models.CharField(max_length=20, choices=PAGE_CHOICES, unique=True)
    heading = models.CharField(max_length=150)
    intro_text = models.TextField(
        blank=True,
        help_text="A short paragraph shown near the top of the page, under the heading.",
    )

    class Meta:
        verbose_name = "Page Content"
        verbose_name_plural = "Page Content (per page)"
        ordering = ["page"]

    def __str__(self):
        return self.get_page_display()

    @classmethod
    def get(cls, page_key, default_heading="", default_intro=""):
        """Fetch a page's content, creating sensible defaults on first use
        so a freshly-installed site never shows a blank/missing section."""
        obj, _created = cls.objects.get_or_create(
            page=page_key,
            defaults={"heading": default_heading, "intro_text": default_intro},
        )
        return obj


class TrustBadge(models.Model):
    """One "why choose us" badge shown on the homepage (US-1.3)."""

    icon_class = models.CharField(
        max_length=50,
        default="bi-patch-check",
        help_text=(
            "A Bootstrap Icons class name, e.g. 'bi-patch-check'. "
            "Browse available icons at https://icons.getbootstrap.com/"
        ),
    )
    title = models.CharField(max_length=50, help_text="e.g. 'Fully Insured'")
    description = models.CharField(
        max_length=150,
        blank=True,
        help_text="Optional one-line explanation shown under the title.",
    )
    order = models.PositiveIntegerField(
        default=0, help_text="Badges are displayed left-to-right in ascending order."
    )

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Trust Badge"

    def __str__(self):
        return self.title
