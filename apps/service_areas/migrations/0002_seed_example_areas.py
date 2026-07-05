"""
Seed a small set of example regions/suburbs so the Service Areas page isn't
empty on first launch. This is clearly placeholder/example data -- the
client is expected to replace it with their real coverage area via the
Django admin (US-7.5).
"""

from django.db import migrations

REGIONS = [
    ("Sydney CBD & Inner City", ["Sydney", "Surry Hills", "Pyrmont", "Ultimo"]),
    ("Inner West", ["Newtown", "Marrickville", "Leichhardt", "Balmain"]),
    ("Western Sydney", ["Parramatta", "Blacktown", "Penrith"]),
]


def seed_service_areas(apps, schema_editor):
    Region = apps.get_model("service_areas", "Region")
    Suburb = apps.get_model("service_areas", "Suburb")

    for order, (region_name, suburb_names) in enumerate(REGIONS):
        region, _created = Region.objects.get_or_create(
            name=region_name, defaults={"order": order}
        )
        for sub_order, suburb_name in enumerate(suburb_names):
            Suburb.objects.get_or_create(
                name=suburb_name, region=region, defaults={"order": sub_order}
            )


def unseed_service_areas(apps, schema_editor):
    Region = apps.get_model("service_areas", "Region")
    names = [name for name, _ in REGIONS]
    Region.objects.filter(name__in=names).delete()  # cascades to Suburb via SET_NULL? see note

    # Region.suburbs uses on_delete=SET_NULL, so deleting the Region does NOT
    # remove the Suburb rows -- clean those up explicitly on reversal too.
    Suburb = apps.get_model("service_areas", "Suburb")
    example_suburbs = [s for _, suburbs in REGIONS for s in suburbs]
    Suburb.objects.filter(name__in=example_suburbs, region__isnull=True).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("service_areas", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_service_areas, unseed_service_areas),
    ]
