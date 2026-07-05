from django.contrib import admin

from .models import Region, Suburb


class SuburbInline(admin.TabularInline):
    model = Suburb
    extra = 1
    fields = ("name", "order")


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ("name", "order")
    list_editable = ("order",)
    inlines = [SuburbInline]


@admin.register(Suburb)
class SuburbAdmin(admin.ModelAdmin):
    list_display = ("name", "region", "order")
    list_editable = ("order",)
    list_filter = ("region",)
    search_fields = ("name",)
