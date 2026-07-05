from django.contrib import admin

from .models import GalleryImage


@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ("__str__", "category", "order", "uploaded_at")
    list_editable = ("order",)
    list_filter = ("category",)
    fields = ("image", "alt_text", "caption", "category", "order")
