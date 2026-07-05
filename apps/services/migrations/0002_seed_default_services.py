"""
Seed the 7 service categories and their sub-services exactly as specified in
US-3.1, with the specialised add-on services (US-3.4) flagged via
`is_addon=True` so the template can badge them separately.

As with the core app's seed migration, this is placeholder content the
client is expected to refine via the Django admin (US-7.3) -- it exists so
the Services page (and the homepage summary, and the quote form's dropdown)
aren't empty on day one.
"""

from django.db import migrations
from django.utils.text import slugify

CATEGORIES = [
    {
        "name": "Residential",
        "icon_class": "bi-house-door",
        "short_description": "Regular and one-off cleaning for homes, apartments and rentals.",
        "sub_services": [
            ("Regular House Cleaning", "Weekly, fortnightly or monthly cleaning for your home.", False),
            ("End of Lease Cleaning", "Thorough cleaning when moving out of a rental property.", False),
            ("Bond Back Cleaning", "Detailed cleaning designed to help secure your full bond.", False),
            ("Airbnb / Short Stay Cleaning", "Fast turnaround cleaning between guest stays.", False),
            ("Deep Cleaning", "A top-to-bottom deep clean for homes that need extra attention.", False),
        ],
    },
    {
        "name": "Commercial",
        "icon_class": "bi-building",
        "short_description": "Reliable cleaning plans for offices, healthcare and retail spaces.",
        "sub_services": [
            ("Office Cleaning", "Daily or scheduled cleaning for office spaces.", False),
            ("Medical & Healthcare Cleaning", "Hygiene-focused cleaning for clinics and healthcare facilities.", False),
            ("Retail Cleaning", "Cleaning for shopfronts and retail spaces.", False),
            ("Daily / Weekly / Custom Plans", "Flexible scheduling built around your business hours.", False),
        ],
    },
    {
        "name": "Building & Industrial",
        "icon_class": "bi-tools",
        "short_description": "Maintenance cleaning for industrial sites, warehouses and common areas.",
        "sub_services": [
            ("Building Maintenance Cleaning", "Ongoing cleaning to keep buildings presentable and safe.", False),
            ("Industrial Site Cleaning", "Cleaning for active industrial work sites.", False),
            ("Warehouse & Factory Cleaning", "Large-scale cleaning for warehouses and factory floors.", False),
            ("Common Area Cleaning", "Cleaning for shared lobbies, stairwells and corridors.", False),
        ],
    },
    {
        "name": "Hospitality & Kitchen",
        "icon_class": "bi-cup-hot",
        "short_description": "Hygiene-first cleaning for restaurants, kitchens and hospitality venues.",
        "sub_services": [
            ("Restaurant Cleaning", "Front and back-of-house cleaning for restaurants.", False),
            ("Commercial Kitchen Cleaning", "Deep cleaning that meets commercial kitchen hygiene standards.", False),
            ("Hospitality Venue Cleaning", "Cleaning for bars, function centres and event venues.", False),
            ("Café & Food Outlet Cleaning", "Cleaning tailored to fast-paced food outlets.", False),
        ],
    },
    {
        "name": "Specialised",
        "icon_class": "bi-stars",
        "short_description": "Add-on specialist services for carpets, floors, windows and pressure washing.",
        "sub_services": [
            ("Carpet & Grout Cleaning", "Professional deep cleaning for carpets and grout lines.", True),
            ("Floor Cleaning & Polishing", "Stripping, sealing and polishing for hard floors.", False),
            ("Window Cleaning (Interior & Exterior)", "Streak-free window cleaning inside and out.", False),
            ("Window Cleaning - Water-Fed Pole", "Safe, ground-based cleaning for high-rise windows.", True),
            ("High Pressure Washing", "Pressure washing for driveways, paths and exterior surfaces.", True),
            ("Tile & Grout Cleaning", "Restorative cleaning for tiled floors and walls.", True),
        ],
    },
    {
        "name": "Aged Care",
        "icon_class": "bi-heart-pulse",
        "short_description": "Hygiene-focused cleaning for aged care facilities and residents.",
        "sub_services": [
            ("Aged Care Facility Cleaning", "Comprehensive cleaning for aged care facilities.", False),
            ("Hygiene-Focused Cleaning", "Cleaning protocols designed to reduce infection risk.", False),
            ("Common Area & Room Cleaning", "Cleaning for shared spaces and individual resident rooms.", False),
            ("Restroom Sanitisation", "Thorough sanitisation of restrooms and bathrooms.", False),
        ],
    },
    {
        "name": "Outdoor",
        "icon_class": "bi-tree",
        "short_description": "Lawn, garden and outdoor maintenance to keep your grounds tidy.",
        "sub_services": [
            ("Lawn Mowing", "Regular lawn mowing for homes and businesses.", False),
            ("Garden Maintenance", "General garden upkeep and tidying.", False),
            ("Weed Control", "Treatment and removal of weeds from garden beds and paths.", False),
            ("Edge Trimming", "Neat edging along paths, driveways and garden beds.", False),
            ("Green Waste Removal", "Removal of clippings, leaves and other green waste.", False),
        ],
    },
]


def seed_services(apps, schema_editor):
    ServiceCategory = apps.get_model("services", "ServiceCategory")
    SubService = apps.get_model("services", "SubService")

    for order, category_data in enumerate(CATEGORIES):
        category, _created = ServiceCategory.objects.get_or_create(
            name=category_data["name"],
            defaults={
                "slug": slugify(category_data["name"]),
                "icon_class": category_data["icon_class"],
                "short_description": category_data["short_description"],
                "order": order,
            },
        )
        for sub_order, (name, description, is_addon) in enumerate(category_data["sub_services"]):
            SubService.objects.get_or_create(
                category=category,
                name=name,
                defaults={
                    "description": description,
                    "is_addon": is_addon,
                    "order": sub_order,
                },
            )


def unseed_services(apps, schema_editor):
    ServiceCategory = apps.get_model("services", "ServiceCategory")
    names = [c["name"] for c in CATEGORIES]
    ServiceCategory.objects.filter(name__in=names).delete()  # cascades to SubService


class Migration(migrations.Migration):

    dependencies = [
        ("services", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_services, unseed_services),
    ]
