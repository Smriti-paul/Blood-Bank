from django.contrib import admin
from .models import DonorProfile


@admin.register(DonorProfile)
class DonorProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "is_available", "is_verified", "rating", "total_donations", "updated_at")
    list_filter = ("is_available", "is_verified", "updated_at")
    search_fields = ("user__email", "address", "city")
    readonly_fields = ("total_donations", "updated_at")
    fieldsets = (
        ("User", {"fields": ("user",)}),
        ("Location", {"fields": ("latitude", "longitude", "address", "city")}),
        ("Availability", {"fields": ("is_available", "last_donation_date")}),
        ("Verification & Rating", {"fields": ("is_verified", "rating", "total_donations")}),
        ("Metadata", {"fields": ("updated_at",), "classes": ("collapse",)}),
    )

