"""
Smoke tests for the Home and About pages, and the singleton/PageContent
CMS building blocks other apps rely on.
"""

from django.test import TestCase
from django.urls import reverse

from .models import HeroSection, PageContent, SiteSettings, TrustBadge


class SingletonModelTests(TestCase):
    def test_site_settings_load_creates_and_reuses_one_row(self):
        settings_obj = SiteSettings.load()
        self.assertEqual(SiteSettings.objects.count(), 1)
        # Calling load() again must NOT create a second row.
        settings_obj_again = SiteSettings.load()
        self.assertEqual(settings_obj.pk, settings_obj_again.pk)
        self.assertEqual(SiteSettings.objects.count(), 1)

    def test_singleton_delete_is_a_no_op(self):
        settings_obj = SiteSettings.load()
        settings_obj.delete()
        self.assertEqual(SiteSettings.objects.count(), 1)

    def test_hero_section_singleton(self):
        hero = HeroSection.load()
        self.assertEqual(HeroSection.objects.count(), 1)
        self.assertEqual(hero.cta_text, "Get a Free Quote")


class PageContentTests(TestCase):
    def test_get_creates_with_defaults_on_first_use(self):
        # The seed migration already creates a PageContent row for every
        # page, so remove it first to genuinely test "first use" behaviour.
        PageContent.objects.filter(page=PageContent.HOME).delete()
        page = PageContent.get(
            PageContent.HOME, default_heading="Test Heading", default_intro="Test intro"
        )
        self.assertEqual(page.heading, "Test Heading")
        self.assertEqual(PageContent.objects.filter(page=PageContent.HOME).count(), 1)

    def test_get_does_not_overwrite_existing_content(self):
        existing = PageContent.objects.get(page=PageContent.ABOUT)
        existing.heading = "Custom heading"
        existing.save()
        page = PageContent.get(PageContent.ABOUT, default_heading="Should not be used")
        self.assertEqual(page.heading, "Custom heading")


class HomePageViewTests(TestCase):
    def test_home_page_loads(self):
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Get a Free Quote")

    def test_home_page_shows_trust_badges(self):
        TrustBadge.objects.create(title="Fully Insured", icon_class="bi-shield-check", order=0)
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, "Fully Insured")


class AboutPageViewTests(TestCase):
    def test_about_page_loads(self):
        response = self.client.get(reverse("core:about"))
        self.assertEqual(response.status_code, 200)
