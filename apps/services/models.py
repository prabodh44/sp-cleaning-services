"""
Models for Epic 3 (Services).

ServiceCategory
    One of the 7 top-level categories (Residential, Commercial, Building &
    Industrial, Hospitality & Kitchen, Specialised, Aged Care, Outdoor).
    Also reused on the homepage (US-1.2) as summary cards.

SubService
    An individual offering within a category (e.g. "End of Lease Cleaning"
    under Residential). The `is_addon` flag lets the client mark
    specialised add-ons (carpet & grout, water-fed pole window cleaning,
    high pressure washing, tile & grout -- US-3.4) so the template can show
    an "Add-on" badge without needing a separate model.
"""

from django.db import models
from django.utils.text import slugify


class ServiceCategory(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(
        max_length=110,
        unique=True,
        blank=True,
        help_text="Auto-generated from the name if left blank. Used in page anchor links.",
    )
    icon_class = models.CharField(
        max_length=50,
        default="bi-stars",
        help_text=(
            "A Bootstrap Icons class name, e.g. 'bi-house-door'. "
            "Browse available icons at https://icons.getbootstrap.com/"
        ),
    )
    short_description = models.CharField(
        max_length=200,
        help_text="One or two sentences shown on the category card (Home & Services pages).",
    )
    order = models.PositiveIntegerField(
        default=0, help_text="Categories are displayed in ascending order."
    )

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Service Category"
        verbose_name_plural = "Service Categories"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class SubService(models.Model):
    category = models.ForeignKey(
        ServiceCategory, on_delete=models.CASCADE, related_name="sub_services"
    )
    name = models.CharField(max_length=150)
    description = models.CharField(max_length=250, blank=True)
    is_addon = models.BooleanField(
        default=False,
        help_text=(
            "Tick this for specialised add-on services (e.g. carpet & grout, "
            "water-fed pole window cleaning, high pressure washing) so they're "
            "highlighted separately with an 'Add-on' badge (US-3.4)."
        ),
    )
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Sub-service"

    def __str__(self):
        return f"{self.name} ({self.category.name})"
