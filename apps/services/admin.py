from django.contrib import admin

from .models import ServiceCategory, SubService


class SubServiceInline(admin.TabularInline):
    model = SubService
    extra = 1
    fields = ("name", "description", "is_addon", "order")


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "order", "icon_class")
    list_editable = ("order",)
    prepopulated_fields = {"slug": ("name",)}
    inlines = [SubServiceInline]
    fields = ("name", "slug", "icon_class", "short_description", "order")


@admin.register(SubService)
class SubServiceAdmin(admin.ModelAdmin):
    # Sub-services are usually managed inline under their category, but a
    # standalone list is also handy for quickly editing many at once.
    list_display = ("name", "category", "is_addon", "order")
    list_editable = ("is_addon", "order")
    list_filter = ("category", "is_addon")
    search_fields = ("name", "description")
