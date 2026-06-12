from rest_framework import serializers
from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = [
            "id",
            "title",
            "message",
            "notification_type",
            "is_read",
            "request_id",
            "actor_id",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class NotificationListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list views"""

    class Meta:
        model = Notification
        fields = [
            "id",
            "title",
            "notification_type",
            "is_read",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class MarkNotificationAsReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ["is_read"]
