"""
Seed the initial, editable CMS content so the site looks complete the moment
it's deployed, instead of showing blank sections until the client logs in
and fills everything out. Every value here is placeholder copy meant to be
edited via the Django admin (Epic 7) -- nothing here is hard-coded into a
template.

Using data migrations (rather than a fixtures file or a management command)
means this content is created automatically and exactly once, in the right
order, on `python manage.py migrate` -- exactly like the schema itself.
"""

from django.db import migrations


def seed_content(apps, schema_editor):
    SiteSettings = apps.get_model("core", "SiteSettings")
    HeroSection = apps.get_model("core", "HeroSection")
    PageContent = apps.get_model("core", "PageContent")
    TrustBadge = apps.get_model("core", "TrustBadge")

    # --- Site-wide settings (one row) --------------------------------------
    SiteSettings.objects.get_or_create(pk=1)  # field defaults from the model apply

    # --- Homepage hero banner (one row) ------------------------------------
    HeroSection.objects.get_or_create(pk=1)

    # --- Per-page heading/intro copy (one row per page) ---------------------
    page_defaults = [
        (
            "home",
            "Our Services",
            "We offer a full range of professional cleaning solutions for "
            "every type of space.",
        ),
        (
            "about",
            "About SP Cleaning Services",
            "SP Cleaning Services was founded to make it easy for homes and "
            "businesses to stay spotless, healthy and welcoming. Our fully "
            "insured, experienced team takes pride in the details, and we "
            "use eco-friendly products wherever possible so a clean space "
            "never comes at the cost of a healthy one.\n\n"
            "Edit this from the Django admin under Site Content & Settings "
            "-> Page Content -> About Us.",
        ),
        (
            "services",
            "Our Services",
            "Browse our full range of cleaning services below. Can't see "
            "exactly what you need? Get in touch and we'll tailor a plan "
            "for you.",
        ),
        (
            "service_areas",
            "Areas We Service",
            "We proudly service the following suburbs and surrounding "
            "areas. Don't see your suburb listed? Contact us -- we're "
            "always expanding our coverage.",
        ),
        (
            "gallery",
            "Our Work",
            "A look at some of our recent jobs. Get in touch for a free "
            "quote on your space.",
        ),
        (
            "contact",
            "Contact Us & Get a Free Quote",
            "Fill out the form below with a few details about the job and "
            "we'll send you a free, no-obligation quote.",
        ),
    ]
    for page_key, heading, intro in page_defaults:
        PageContent.objects.get_or_create(
            page=page_key, defaults={"heading": heading, "intro_text": intro}
        )

    # --- Trust badges (US-1.3) ----------------------------------------------
    badges = [
        ("bi-award", "Professional", "Trained, uniformed cleaning teams"),
        ("bi-flower1", "Eco-Friendly", "Environmentally responsible products"),
        ("bi-patch-check", "Quality Guarantee", "Not happy? We'll make it right"),
        ("bi-shield-check", "Fully Insured", "Complete peace of mind on every job"),
        ("bi-calendar2-check", "Flexible Plans", "One-off, weekly or custom schedules"),
    ]
    for order, (icon_class, title, description) in enumerate(badges):
        TrustBadge.objects.get_or_create(
            title=title,
            defaults={"icon_class": icon_class, "description": description, "order": order},
        )


def unseed_content(apps, schema_editor):
    # Reversing this migration removes only the seeded rows; if the client
    # has since edited them via the admin, this still just deletes whatever
    # is currently in these (small, easily re-seeded) tables.
    for app_label, model_name in [
        ("core", "TrustBadge"),
        ("core", "PageContent"),
        ("core", "HeroSection"),
        ("core", "SiteSettings"),
    ]:
        apps.get_model(app_label, model_name).objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_content, unseed_content),
    ]
