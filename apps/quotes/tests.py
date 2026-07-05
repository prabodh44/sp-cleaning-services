"""
Tests for the quote request form and Contact page (Epic 6).

Email sending is redirected to Django's in-memory backend for these tests
(via override_settings) so we can assert on what would have been sent
without touching a real mail server.
"""

from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.services.models import ServiceCategory

from .forms import QuoteRequestForm
from .models import QuoteRequest


def _valid_post_data(**overrides):
    category = ServiceCategory.objects.first()
    data = {
        "name": "Test Visitor",
        "phone": "0400000000",
        "email": "",
        "service_category": category.pk,
        "sub_service": "",
        "property_type": QuoteRequest.PropertyType.RESIDENTIAL,
        "suburb": "Testville",
        "message": "Please clean my house.",
    }
    data.update(overrides)
    return data


class QuoteRequestFormTests(TestCase):
    def test_valid_with_phone_only(self):
        form = QuoteRequestForm(data=_valid_post_data(phone="0400000000", email=""))
        self.assertTrue(form.is_valid(), form.errors)

    def test_valid_with_email_only(self):
        form = QuoteRequestForm(data=_valid_post_data(phone="", email="visitor@example.com"))
        self.assertTrue(form.is_valid(), form.errors)

    def test_invalid_without_phone_or_email(self):
        form = QuoteRequestForm(data=_valid_post_data(phone="", email=""))
        self.assertFalse(form.is_valid())
        self.assertIn("phone", form.errors)
        self.assertIn("email", form.errors)

    def test_invalid_without_service_category(self):
        form = QuoteRequestForm(data=_valid_post_data(service_category=""))
        self.assertFalse(form.is_valid())
        self.assertIn("service_category", form.errors)

    def test_invalid_without_suburb(self):
        form = QuoteRequestForm(data=_valid_post_data(suburb=""))
        self.assertFalse(form.is_valid())
        self.assertIn("suburb", form.errors)


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class ContactViewTests(TestCase):
    def test_get_renders_form(self):
        response = self.client.get(reverse("quotes:contact"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Request a Free Quote")

    def test_get_with_service_query_param_preselects_category(self):
        category = ServiceCategory.objects.get(slug="residential")
        response = self.client.get(reverse("quotes:contact"), {"service": "residential"})
        self.assertEqual(response.context["form"].initial.get("service_category"), category.pk)

    def test_valid_post_creates_quote_request_and_redirects(self):
        response = self.client.post(reverse("quotes:contact"), data=_valid_post_data())
        self.assertEqual(response.status_code, 302)
        self.assertEqual(QuoteRequest.objects.count(), 1)

    def test_valid_post_sends_notification_and_confirmation_emails(self):
        self.client.post(
            reverse("quotes:contact"),
            data=_valid_post_data(email="visitor@example.com"),
        )
        self.assertEqual(len(mail.outbox), 2)
        subjects = [m.subject for m in mail.outbox]
        self.assertTrue(any("New Quote Request" in s for s in subjects))
        self.assertTrue(any("received your quote request" in s for s in subjects))

    def test_no_confirmation_email_when_only_phone_given(self):
        self.client.post(reverse("quotes:contact"), data=_valid_post_data(phone="0400000000", email=""))
        # Only the business notification should be sent -- no visitor email address to confirm to.
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("New Quote Request", mail.outbox[0].subject)

    def test_invalid_post_does_not_create_quote_request(self):
        self.client.post(reverse("quotes:contact"), data=_valid_post_data(phone="", email=""))
        self.assertEqual(QuoteRequest.objects.count(), 0)

    def test_invalid_post_preserves_submitted_values(self):
        response = self.client.post(
            reverse("quotes:contact"), data=_valid_post_data(phone="", email="", name="Keep Me")
        )
        self.assertContains(response, "Keep Me")

    def test_quote_request_saved_even_if_email_sending_fails(self):
        # Simulate a broken mail server. The lead must still be saved
        # (US-6.7) and the view must not raise/500 (US-6.2).
        from unittest.mock import patch

        with patch("apps.quotes.emails.send_mail", side_effect=RuntimeError("SMTP down")):
            response = self.client.post(
                reverse("quotes:contact"),
                data=_valid_post_data(email="visitor@example.com"),
            )
        self.assertEqual(response.status_code, 302)
        quote_request = QuoteRequest.objects.get()
        self.assertFalse(quote_request.notification_email_sent)
        self.assertFalse(quote_request.confirmation_email_sent)


class QuoteRequestAdminTests(TestCase):
    def test_admin_disallows_manual_add(self):
        from django.contrib.admin.sites import site

        admin_instance = site._registry[QuoteRequest]
        self.assertFalse(admin_instance.has_add_permission(None))
