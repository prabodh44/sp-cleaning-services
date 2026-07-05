"""
Shared abstract model mixins used across the project's CMS models.

SingletonModel
    Several pieces of content only ever need ONE row (business-wide settings,
    the homepage hero banner). Rather than building a custom "page builder",
    we model these as a single database row that is always loaded/edited via
    its primary key (1). This keeps the Django admin simple for a
    non-technical client: there is exactly one "Site Settings" screen, not a
    list they could accidentally duplicate.

SEOFields
    Every public page needs an editable <title> and meta description so the
    client can control how the page appears in Google search results
    (US-8.3). Mixing this in once avoids repeating the same two fields on
    every content model.
"""

from django.db import models


class SingletonModel(models.Model):
    """Abstract base class for models that should only ever have one row."""

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        # Force every save to use primary key 1, so a second "instance" can
        # never accidentally be created via the ORM.
        self.pk = 1
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        # Deleting the single settings/hero row would break the whole site
        # (templates assume it always exists), so deletion is a no-op.
        pass

    @classmethod
    def load(cls):
        """Return the single instance, creating it with field defaults on
        first use so templates and the admin never have to handle "does not
        exist yet" as a special case."""
        obj, _created = cls.objects.get_or_create(pk=1)
        return obj


class SEOFields(models.Model):
    """Abstract mixin adding client-editable SEO metadata to a page."""

    meta_title = models.CharField(
        max_length=60,
        blank=True,
        help_text=(
            "Shown as the page title in the browser tab and in Google search "
            "results. Aim for under 60 characters. Leave blank to use the "
            "default site name."
        ),
    )
    meta_description = models.CharField(
        max_length=160,
        blank=True,
        help_text=(
            "The short summary shown under the page title in Google search "
            "results. Aim for under 160 characters. Leave blank to use the "
            "page heading instead."
        ),
    )

    class Meta:
        abstract = True
