from rest_framework import serializers

from .models import BloodInventory, BloodRequest


class BloodInventorySerializer(serializers.ModelSerializer):
    class Meta:
        model = BloodInventory
        fields = ("group", "units", "updated_at")


class BloodRequestSerializer(serializers.ModelSerializer):
    requester_email = serializers.EmailField(source="requester.email", read_only=True)
    fulfilled_by_email = serializers.EmailField(source="fulfilled_by.email", read_only=True)

    class Meta:
        model = BloodRequest
        fields = (
            "id",
            "requester",
            "requester_email",
            "fulfilled_by",
            "fulfilled_by_email",
            "blood_group",
            "units",
            "patient_name",
            "contact_phone",
            "location",
            "notes",
            "needed_by",
            "status",
            "fulfilled_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "requester",
            "fulfilled_by",
            "status",
            "fulfilled_at",
            "created_at",
            "updated_at",
        )


class RecentActivitySerializer(serializers.Serializer):
    id = serializers.CharField()
    icon = serializers.CharField()
    iconBg = serializers.CharField()
    title = serializers.CharField()
    desc = serializers.CharField()
    time = serializers.CharField()
    unread = serializers.BooleanField()


class DonationHistorySerializer(serializers.Serializer):
    id = serializers.IntegerField()
    hospital = serializers.CharField()
    date = serializers.CharField()
    group = serializers.CharField()
    units = serializers.IntegerField()


class DonationCooldownSerializer(serializers.Serializer):
    last_donation_at = serializers.DateTimeField(allow_null=True)
    next_eligible_at = serializers.DateTimeField(allow_null=True)
    days_remaining = serializers.IntegerField()
    can_donate = serializers.BooleanField()
