from rest_framework import serializers

from .models import BloodInventory, BloodRequest


class BloodInventorySerializer(serializers.ModelSerializer):
    class Meta:
        model = BloodInventory
        fields = ("group", "units", "updated_at")


class BloodRequestSerializer(serializers.ModelSerializer):
    requester_email = serializers.EmailField(source="requester.email", read_only=True)

    class Meta:
        model = BloodRequest
        fields = (
            "id",
            "requester",
            "requester_email",
            "blood_group",
            "units",
            "patient_name",
            "contact_phone",
            "location",
            "notes",
            "needed_by",
            "status",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "requester",
            "status",
            "created_at",
            "updated_at",
        )
