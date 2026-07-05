"""
Admin mixin for "singleton" models (SiteSettings, HeroSection): models that
should always have exactly one row, edited from one screen, with no list of
multiple entries to get confused by.

Without this mixin, the Django admin would show a changelist ("Site Settings
1 of 1") that the client would have to click into every time, and nothing
would stop them from creating a second row by mistake. This mixin:

    1. Hides the "Add" button once the single row exists.
    2. Hides the "Delete" action entirely (deleting it would break the site).
    3. Redirects the changelist straight to the single row's edit form, so
       clicking "Site Settings" in the admin sidebar goes directly to the
       fields the client wants to edit.
"""

from django.shortcuts import redirect
from django.urls import reverse


class SingletonAdminMixin:
    def has_add_permission(self, request):
        # Only allow "Add" if no row exists yet (should only ever happen once,
        # right after a fresh `migrate`, before the seed data migration runs).
        return not self.model.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = self.model.load()
        url = reverse(
            f"admin:{self.model._meta.app_label}_{self.model._meta.model_name}_change",
            args=[obj.pk],
        )
        return redirect(url)
