"""
Quote request form (US-6.1).

Uses Django's ModelForm so field-level validation (required fields, valid
email format, max lengths) comes for free from the QuoteRequest model, and
the phone-or-email invariant (see QuoteRequest.clean) is enforced
automatically when the form validates.
"""

from django import forms

from apps.services.models import ServiceCategory, SubService

from .models import QuoteRequest

# Shared Bootstrap classes applied to every text-like input so the form
# matches the rest of the site without needing django-crispy-forms.
_TEXT_INPUT_CLASS = "form-control"
_SELECT_CLASS = "form-select"


class SubServiceChoiceField(forms.ModelChoiceField):
    """Labels each option as 'Category — Sub-service' so the dropdown is
    still meaningful before JavaScript filters it to the chosen category
    (progressive enhancement / graceful degradation without JS)."""

    def label_from_instance(self, obj):
        suffix = " (Add-on service)" if obj.is_addon else ""
        return f"{obj.category.name} — {obj.name}{suffix}"


class QuoteRequestForm(forms.ModelForm):
    service_category = forms.ModelChoiceField(
        queryset=ServiceCategory.objects.all(),
        empty_label="Select a service type…",
        widget=forms.Select(attrs={"class": _SELECT_CLASS, "id": "id_service_category"}),
        label="Service Type",
    )
    sub_service = SubServiceChoiceField(
        queryset=SubService.objects.select_related("category").all(),
        required=False,
        empty_label="Select a service type above first…",
        widget=forms.Select(attrs={"class": _SELECT_CLASS, "id": "id_sub_service"}),
        label="Specific Service (optional)",
    )

    class Meta:
        model = QuoteRequest
        fields = [
            "name",
            "phone",
            "email",
            "service_category",
            "sub_service",
            "property_type",
            "suburb",
            "message",
        ]
        widgets = {
            "name": forms.TextInput(
                attrs={"class": _TEXT_INPUT_CLASS, "placeholder": "Your full name"}
            ),
            "phone": forms.TextInput(
                attrs={"class": _TEXT_INPUT_CLASS, "placeholder": "04xx xxx xxx"}
            ),
            "email": forms.EmailInput(
                attrs={"class": _TEXT_INPUT_CLASS, "placeholder": "you@example.com"}
            ),
            "property_type": forms.Select(attrs={"class": _SELECT_CLASS}),
            "suburb": forms.TextInput(
                attrs={"class": _TEXT_INPUT_CLASS, "placeholder": "e.g. Parramatta"}
            ),
            "message": forms.Textarea(
                attrs={
                    "class": _TEXT_INPUT_CLASS,
                    "rows": 4,
                    "placeholder": "Tell us a bit more about the job (optional)",
                }
            ),
        }
        labels = {
            "suburb": "Suburb",
            "message": "Message / Details",
        }

    def clean(self):
        cleaned_data = super().clean()
        phone = cleaned_data.get("phone")
        email = cleaned_data.get("email")
        if not phone and not email:
            # Attach the error to both fields so the visitor immediately sees
            # which two fields to fix, in addition to the model-level check.
            error = "Provide at least a phone number or an email address."
            self.add_error("phone", error)
            self.add_error("email", error)
        return cleaned_data
