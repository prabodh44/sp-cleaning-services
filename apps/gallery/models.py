"""
Model for Epic 5 ("Our Work" gallery).

A single GalleryImage model covers uploading, reordering (via `order`) and
deleting photos entirely from the Django admin (US-7.4). The optional
`category` link records which service the photo represents; it isn't used
for filtering in this MVP (US-5.2, a "should-have"), but capturing it now
means that a filter UI can be added later purely as a template/view change,
with no data migration needed.
"""

from django.db import models

from apps.services.models import ServiceCategory


class GalleryImage(models.Model):
    image = models.ImageField(
        upload_to="gallery/",
        help_text="Recommended: landscape photos, at least 1200px wide, under 5MB.",
    )
    alt_text = models.CharField(
        max_length=200,
        help_text="Describes the photo for screen readers and SEO, e.g. "
        "'Spotless commercial kitchen floor after deep clean'.",
    )
    caption = models.CharField(max_length=200, blank=True)
    category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="gallery_images",
        help_text="Optional: which service this photo showcases.",
    )
    order = models.PositiveIntegerField(
        default=0, help_text="Photos are displayed in ascending order (drag order here)."
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "-uploaded_at"]

    def __str__(self):
        return self.caption or self.alt_text
