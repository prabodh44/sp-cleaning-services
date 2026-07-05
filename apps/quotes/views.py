"""
Contact & Free Quote Request page (Epic 6).

Flow for POST (US-6.1, US-6.2, US-6.3, US-6.7):
    1. Validate the submitted form.
    2. If invalid: re-render the SAME page with the bound form, so every
       field the visitor already filled in is preserved and the specific
       errors are shown (US-6.1 acceptance criteria).
    3. If valid: save the QuoteRequest to the database FIRST (US-6.7), then
       attempt the two emails. Email failures are logged but never prevent
       the visitor from seeing a success message, and never lose the lead,
       because it's already safely in the database.
    4. Redirect back to the contact page (Post/Redirect/Get) so refreshing
       the success page doesn't resubmit the form.
"""

from django.contrib import messages
from django.shortcuts import redirect, render
from django.urls import reverse

from apps.core.models import PageContent
from apps.services.models import ServiceCategory

from .emails import send_confirmation_email, send_notification_email
from .forms import QuoteRequestForm


def _subservices_by_category():
    """Build {category_id: [{id, name, is_addon}, ...]} for the quote-form
    JavaScript that dynamically filters the sub-service dropdown once a
    service category is chosen (US-6.1 acceptance criteria).

    Returned as a plain dict (not a JSON string) so the template can safely
    serialise it with Django's `json_script` filter, which HTML/JSON-escapes
    the output correctly for embedding inside a <script> tag -- safer than
    manually building the tag with `json.dumps(...) | safe`.
    """
    data = {}
    for category in ServiceCategory.objects.prefetch_related("sub_services"):
        data[category.pk] = [
            {"id": s.pk, "name": s.name, "is_addon": s.is_addon}
            for s in category.sub_services.all()
        ]
    return data


def contact_view(request):
    page = PageContent.get(
        PageContent.CONTACT,
        default_heading="Contact Us & Get a Free Quote",
        default_intro="Fill out the form below and we'll get back to you with a quote.",
    )

    if request.method == "POST":
        form = QuoteRequestForm(request.POST)
        if form.is_valid():
            quote_request = form.save()  # DB write happens before any email attempt.
            quote_request.notification_email_sent = send_notification_email(quote_request)
            quote_request.confirmation_email_sent = send_confirmation_email(quote_request)
            quote_request.save(
                update_fields=["notification_email_sent", "confirmation_email_sent"]
            )
            messages.success(
                request,
                "Thanks! Your quote request has been received. "
                "We'll be in touch shortly.",
            )
            return redirect(reverse("quotes:contact") + "#quote-form")
        # Invalid: fall through and re-render with the bound form below,
        # which keeps every submitted value and shows field errors.
    else:
        # Pre-select a service category when arriving via a
        # "Request a Quote" link from the Services page (US-3.3),
        # e.g. /contact/?service=residential
        initial = {}
        service_slug = request.GET.get("service")
        if service_slug:
            category = ServiceCategory.objects.filter(slug=service_slug).first()
            if category:
                initial["service_category"] = category.pk
        form = QuoteRequestForm(initial=initial)

    context = {
        "page": page,
        "form": form,
        "subservices_by_category": _subservices_by_category(),
    }
    return render(request, "quotes/contact.html", context)
