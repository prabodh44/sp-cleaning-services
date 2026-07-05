"""
Model for Epic 6 (Contact & Free Quote Request).

QuoteRequest stores every submission regardless of whether the notification
email succeeds (US-6.7: "submissions stored in the database ... so
submissions aren't lost if an email fails to send"). The two boolean flags
record the outcome of each email attempt so a staff member looking at the
Django admin list can see at a glance whether anything needs a manual
follow-up phone call because the notification email failed to send.
"""

from django.core.exceptions import ValidationError
from django.db import models

from apps.services.models import ServiceCategory, SubService


class QuoteRequest(models.Model):
    class PropertyType(models.TextChoices):
        RESIDENTIAL = "residential", "Residential Home"
        COMMERCIAL = "commercial", "Commercial / Office"
        INDUSTRIAL = "industrial", "Industrial / Warehouse"
        HOSPITALITY = "hospitality", "Hospitality / Food Outlet"
        AGED_CARE = "aged_care", "Aged Care Facility"
        OUTDOOR = "outdoor", "Outdoor / Garden"
        OTHER = "other", "Other"

    # --- Contact details ---------------------------------------------------
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)

    # --- What they need -----------------------------------------------------
    service_category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.SET_NULL,
        null=True,
        related_name="quote_requests",
    )
    sub_service = models.ForeignKey(
        SubService,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="quote_requests",
    )
    property_type = models.CharField(max_length=20, choices=PropertyType.choices)
    suburb = models.CharField(max_length=100)
    message = models.TextField(blank=True, help_text="Any extra details the visitor provided.")

    # --- Bookkeeping ---------------------------------------------------------
    created_at = models.DateTimeField(auto_now_add=True)
    notification_email_sent = models.BooleanField(
        default=False,
        help_text="Whether the 'new lead' email to the business inbox succeeded.",
    )
    confirmation_email_sent = models.BooleanField(
        default=False,
        help_text="Whether the 'we received your enquiry' email to the visitor succeeded.",
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Quote Request"

    def __str__(self):
        return f"{self.name} - {self.suburb} ({self.created_at:%d %b %Y})"

    def clean(self):
        super().clean()
        # A visitor must be reachable by at least one method. This is
        # enforced here (not just in the form) so it holds no matter how a
        # QuoteRequest is created.
        if not self.phone and not self.email:
            raise ValidationError(
                "Please provide at least a phone number or an email address so "
                "we can get back to you."
            )
