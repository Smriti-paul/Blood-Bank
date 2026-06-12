from django.contrib import admin

from .models import BloodInventory, BloodRequest


@admin.register(BloodInventory)
class BloodInventoryAdmin(admin.ModelAdmin):
    list_display = ("group", "units", "updated_at")
    list_editable = ("units",)
    ordering = ("group",)


@admin.register(BloodRequest)
class BloodRequestAdmin(admin.ModelAdmin):
    list_display = (
        "blood_group",
        "units",
        "requester",
        "fulfilled_by",
        "status",
        "fulfilled_at",
        "created_at",
    )
    list_filter = ("status", "blood_group")
    search_fields = ("requester__email", "patient_name", "contact_phone")