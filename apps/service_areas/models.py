"""
Models for Epic 4 (Service Areas).

Region      - a grouping label (e.g. "Sydney Metro", "Inner West") so the
              suburb list can be organised rather than one giant flat list
              (US-4.2). Optional: a suburb without a region still displays
              under an "Other Areas" heading.
Suburb      - an individual suburb/area the business services (US-4.1). The
              client can add/edit/remove these freely as the business grows
              (US-7.5) without touching code.
"""

from django.db import models


class Region(models.Model):
    name = models.CharField(max_length=100)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class Suburb(models.Model):
    name = models.CharField(max_length=100)
    region = models.ForeignKey(
        Region,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="suburbs",
        help_text="Optional grouping. Leave blank to list under 'Other Areas'.",
    )
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "Suburbs"

    def __str__(self):
        return self.name
