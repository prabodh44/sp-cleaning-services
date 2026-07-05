"""Tests for the Our Work gallery page."""

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .models import GalleryImage

# A minimal valid 1x1 GIF, used so ImageField validation succeeds without
# needing a real photo file in the test suite.
TINY_GIF = (
    b"GIF87a\x01\x00\x01\x00\x80\x01\x00\x00\x00\x00ccc,\x00"
    b"\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
)


class GalleryViewTests(TestCase):
    def test_empty_gallery_shows_placeholder_message(self):
        response = self.client.get(reverse("gallery:gallery"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "will appear here soon")

    def test_uploaded_image_appears_on_page(self):
        image_file = SimpleUploadedFile("test.gif", TINY_GIF, content_type="image/gif")
        GalleryImage.objects.create(image=image_file, alt_text="A clean kitchen", caption="Test Job")
        response = self.client.get(reverse("gallery:gallery"))
        self.assertContains(response, "Test Job")
