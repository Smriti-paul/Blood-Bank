from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.db.models import Q

from .models import Notification
from .serializers import (
    NotificationSerializer,
    NotificationListSerializer,
    MarkNotificationAsReadSerializer,
)


# Test endpoint to verify notifications app is accessible
@api_view(['GET'])
def notification_test(request):
    """Simple test endpoint - no auth required"""
    return Response({
        "status": "ok",
        "message": "Notifications app is accessible",
        "authenticated": request.user.is_authenticated,
        "user": str(request.user) if request.user.is_authenticated else "anonymous"
    })


class NotificationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing user notifications
    """

    permission_classes = [IsAuthenticated]
    serializer_class = NotificationSerializer

    def get_queryset(self):
        """Return notifications for the authenticated user"""
        return Notification.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        """Use lightweight serializer for list views"""
        if self.action == "list":
            return NotificationListSerializer
        elif self.action == "mark_as_read":
            return MarkNotificationAsReadSerializer
        return NotificationSerializer

    @action(detail=False, methods=["get"])
    def unread_count(self, request):
        """Get count of unread notifications"""
        count = Notification.objects.filter(
            user=request.user, is_read=False
        ).count()
        return Response({"unread_count": count})

    @action(detail=False, methods=["get"])
    def unread(self, request):
        """Get all unread notifications"""
        notifications = Notification.objects.filter(
            user=request.user, is_read=False
        )
        serializer = self.get_serializer(notifications, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["patch"])
    def mark_as_read(self, request, pk=None):
        """Mark a single notification as read"""
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        serializer = self.get_serializer(notification)
        return Response(serializer.data)

    @action(detail=False, methods=["patch"])
    def mark_all_as_read(self, request):
        """Mark all notifications as read"""
        Notification.objects.filter(user=request.user, is_read=False).update(
            is_read=True
        )
        return Response({"status": "All notifications marked as read"})

    @action(detail=False, methods=["delete"])
    def clear_all(self, request):
        """Delete all notifications for the user"""
        Notification.objects.filter(user=request.user).delete()
        return Response({"status": "All notifications deleted"})

    @action(detail=True, methods=["delete"])
    def delete_notification(self, request, pk=None):
        """Delete a specific notification"""
        notification = self.get_object()
        notification.delete()
        return Response({"status": "Notification deleted"})

