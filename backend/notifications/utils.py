"""
Utility functions for creating notifications
"""
from django.utils import timezone
from .models import Notification


def create_notification(
    user_id: int,
    title: str,
    message: str = "",
    notification_type: str = "general",
    request_id: int | None = None,
    actor_id: int | None = None,
) -> Notification:
    """
    Create a notification for a user
    """
    return Notification.objects.create(
        user_id=user_id,
        title=title,
        message=message,
        notification_type=notification_type,
        request_id=request_id,
        actor_id=actor_id,
    )


def notify_blood_request_opened(blood_request) -> None:
    """
    Notify all users of the same blood group about a new blood request
    """
    from users.models import UserProfile

    # Find all donors with matching blood group
    matching_donors = UserProfile.objects.filter(
        role="donor",
        blood_group=blood_request.blood_group,
    ).select_related("user")

    for donor_profile in matching_donors:
        create_notification(
            user_id=donor_profile.user_id,
            title=f"New Blood Request - {blood_request.blood_group}",
            message=f"{blood_request.patient_name} needs {blood_request.units} unit(s) of {blood_request.blood_group} blood. Needed by {blood_request.needed_by}",
            notification_type="request_opened",
            request_id=blood_request.id,
            actor_id=blood_request.requester_id,
        )


def notify_request_fulfilled(blood_request) -> None:
    """
    Notify the requester that their blood request was fulfilled
    """
    create_notification(
        user_id=blood_request.requester_id,
        title="Your Blood Request Was Fulfilled",
        message=f"Your request for {blood_request.blood_group} blood has been fulfilled by {blood_request.fulfilled_by.email if blood_request.fulfilled_by else 'a donor'}",
        notification_type="request_fulfilled",
        request_id=blood_request.id,
        actor_id=blood_request.fulfilled_by_id,
    )


def notify_urgent_request(blood_request) -> None:
    """
    Send urgent notification to all active donors
    """
    from users.models import UserProfile

    active_donors = UserProfile.objects.filter(
        role="donor",
        blood_group=blood_request.blood_group,
    ).select_related("user")

    for donor_profile in active_donors:
        create_notification(
            user_id=donor_profile.user_id,
            title="⚠️ URGENT: Blood Request",
            message=f"Urgent request for {blood_request.blood_group} blood! {blood_request.patient_name} needs {blood_request.units} unit(s) immediately.",
            notification_type="urgent_request",
            request_id=blood_request.id,
            actor_id=blood_request.requester_id,
        )
