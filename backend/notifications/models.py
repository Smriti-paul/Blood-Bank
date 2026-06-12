from django.conf import settings
from django.db import models
from django.utils import timezone


class Notification(models.Model):
    class NotificationType(models.TextChoices):
        REQUEST_OPENED = "request_opened", "New Blood Request"
        REQUEST_FULFILLED = "request_fulfilled", "Request Fulfilled"
        REQUEST_ACCEPTED = "request_accepted", "Your Request Was Accepted"
        REQUEST_REJECTED = "request_rejected", "Your Request Was Rejected"
        DONATION_MATCH = "donation_match", "Blood Type Match Found"
        URGENT_REQUEST = "urgent_request", "Urgent Blood Request"
        PROFILE_INCOMPLETE = "profile_incomplete", "Complete Your Profile"
        GENERAL = "general", "General Notification"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    title = models.CharField(max_length=255)
    message = models.TextField()
    notification_type = models.CharField(
        max_length=50,
        choices=NotificationType.choices,
        default=NotificationType.GENERAL,
    )
    is_read = models.BooleanField(default=False)
    
    # Optional: link to related objects
    request_id = models.PositiveIntegerField(null=True, blank=True)  # blood request ID
    actor_id = models.PositiveIntegerField(null=True, blank=True)  # user who triggered the notification
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.user.email} - {self.title}"
