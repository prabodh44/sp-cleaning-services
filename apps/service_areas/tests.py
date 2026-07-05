"""Tests for the Service Areas page."""

from django.test import TestCase
from django.urls import reverse

from .models import Region, Suburb


class ServiceAreaListViewTests(TestCase):
    def test_page_loads(self):
        response = self.client.get(reverse("service_areas:service_area_list"))
        self.assertEqual(response.status_code, 200)

    def test_suburb_grouped_under_its_region(self):
        region = Region.objects.create(name="Test Region")
        Suburb.objects.create(name="Testville", region=region)
        response = self.client.get(reverse("service_areas:service_area_list"))
        self.assertContains(response, "Test Region")
        self.assertContains(response, "Testville")

    def test_unassigned_suburb_shows_under_other_areas(self):
        Suburb.objects.create(name="NoRegionSuburb", region=None)
        response = self.client.get(reverse("service_areas:service_area_list"))
        self.assertContains(response, "Other Areas")
        self.assertContains(response, "NoRegionSuburb")
