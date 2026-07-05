"""Tests for service category/sub-service models and the Services page."""

from django.test import TestCase
from django.urls import reverse
from django.utils.html import escape

from .models import ServiceCategory, SubService


class ServiceCategoryModelTests(TestCase):
    def test_slug_auto_generated_from_name(self):
        category = ServiceCategory.objects.create(
            name="Pool Cleaning", short_description="Test description"
        )
        self.assertEqual(category.slug, "pool-cleaning")

    def test_explicit_slug_is_not_overwritten(self):
        category = ServiceCategory.objects.create(
            name="Outdoor", slug="custom-slug", short_description="Test"
        )
        self.assertEqual(category.slug, "custom-slug")


class ServiceListViewTests(TestCase):
    def test_seeded_categories_all_appear(self):
        response = self.client.get(reverse("services:service_list"))
        self.assertEqual(response.status_code, 200)
        for name in [
            "Residential",
            "Commercial",
            "Building & Industrial",
            "Hospitality & Kitchen",
            "Specialised",
            "Aged Care",
            "Outdoor",
        ]:
            self.assertContains(response, escape(name))

    def test_addon_subservices_are_flagged(self):
        addons = SubService.objects.filter(is_addon=True)
        self.assertGreater(addons.count(), 0)
        response = self.client.get(reverse("services:service_list"))
        self.assertContains(response, "Add-on")
