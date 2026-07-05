from django.contrib import admin

from .models import QuoteRequest


@admin.register(QuoteRequest)
class QuoteRequestAdmin(admin.ModelAdmin):
    """
    Read-only "inbox" for quote requests (US-6.7).

    There's no separate leads dashboard by design (see project scope) -- the
    Django admin list below IS the retrieval mechanism if a notification
    email ever fails to send. All fields are read-only because these rows
    represent what a visitor actually submitted; staff shouldn't be able to
    silently alter someone's enquiry.
    """

    list_display = (
        "name",
        "suburb",
        "service_category",
        "property_type",
        "created_at",
        "notification_email_sent",
        "confirmation_email_sent",
    )
    list_filter = ("property_type", "service_category", "created_at", "notification_email_sent")
    search_fields = ("name", "email", "phone", "suburb", "message")
    date_hierarchy = "created_at"

    readonly_fields = [f.name for f in QuoteRequest._meta.fields]

    def has_add_permission(self, request):
        # Quote requests are only ever created by visitors via the public
        # contact form, never manually in the admin.
        return False
