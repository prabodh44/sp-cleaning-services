"""
Email sending for quote requests (US-6.2 notification, US-6.3 confirmation).

Both functions are deliberately "best effort": they catch every exception
that email sending can raise, log it, and return True/False rather than
letting the exception bubble up. This matters because the QuoteRequest is
always saved to the database BEFORE either email is attempted (see
views.contact_view) -- a broken SMTP server must never cause a visitor's
enquiry to be lost, and must never show the visitor a confusing 500 error
after they've already been told "thanks, we got it".

Failures are logged via the 'apps.quotes' logger (configured in
config/settings.py to write to both the console and logs/quote_emails.log)
so that, even without a leads dashboard, a failed send is discoverable
rather than silently disappearing (US-6.2 acceptance criteria).
"""

import logging

from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger("apps.quotes")


def send_notification_email(quote_request):
    """Email the business inbox about a new quote request.

    Returns True if the send appeared to succeed, False otherwise. The
    caller is responsible for persisting the result onto the QuoteRequest.
    """
    subject = f"New Quote Request: {quote_request.name} ({quote_request.suburb})"
    lines = [
        "A new quote request was submitted on the website.",
        "",
        f"Name: {quote_request.name}",
        f"Phone: {quote_request.phone or '(not provided)'}",
        f"Email: {quote_request.email or '(not provided)'}",
        f"Service type: {quote_request.service_category}",
        f"Specific service: {quote_request.sub_service or '(not specified)'}",
        f"Property type: {quote_request.get_property_type_display()}",
        f"Suburb: {quote_request.suburb}",
        "",
        "Message:",
        quote_request.message or "(no additional message provided)",
        "",
        f"Submitted: {quote_request.created_at:%d %b %Y, %I:%M %p}",
    ]
    body = "\n".join(lines)

    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.QUOTE_NOTIFICATION_EMAIL],
            # Lets the business hit "Reply" in their inbox and email the
            # visitor directly, if they provided an email address.
            fail_silently=False,
        )
    except Exception:
        logger.exception(
            "Failed to send quote NOTIFICATION email for QuoteRequest id=%s",
            quote_request.pk,
        )
        return False

    logger.info("Sent quote notification email for QuoteRequest id=%s", quote_request.pk)
    return True


def send_confirmation_email(quote_request):
    """Email the visitor to confirm their enquiry was received (US-6.3).

    Silently does nothing (returns False) if no email address was provided,
    since a phone-only enquiry has nowhere to send a confirmation.
    """
    if not quote_request.email:
        return False

    subject = "We've received your quote request - SP Facilities Management"
    lines = [
        f"Hi {quote_request.name},",
        "",
        "Thanks for reaching out to SP Facilities Management! We've received your "
        "quote request and one of our team will be in touch shortly.",
        "",
        "Here's a summary of what you sent us:",
        f"  Service type: {quote_request.service_category}",
        f"  Specific service: {quote_request.sub_service or '(not specified)'}",
        f"  Property type: {quote_request.get_property_type_display()}",
        f"  Suburb: {quote_request.suburb}",
        "",
        "If any of these details are incorrect, just reply to this email.",
        "",
        "Kind regards,",
        "SP Facilities Management",
    ]
    body = "\n".join(lines)

    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[quote_request.email],
            fail_silently=False,
        )
    except Exception:
        logger.exception(
            "Failed to send quote CONFIRMATION email for QuoteRequest id=%s",
            quote_request.pk,
        )
        return False

    logger.info("Sent quote confirmation email for QuoteRequest id=%s", quote_request.pk)
    return True
