"""
Signals for notifications
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from bb_requests.models import BloodRequest
from notifications.utils import notify_blood_request_opened, notify_request_fulfilled, notify_urgent_request


@receiver(post_save, sender=BloodRequest)
def blood_request_created(sender, instance: BloodRequest, created: bool, **kwargs):
    """
    Create notifications when a blood request is created or updated
    """
    if created:
        # For urgent requests (needed within 24 hours), send urgent notification
        from django.utils import timezone
        from datetime import timedelta

        if instance.needed_by:
            hours_until_needed = (instance.needed_by - timezone.now().date()).days
            if hours_until_needed <= 1:
                notify_urgent_request(instance)
            else:
                notify_blood_request_opened(instance)
        else:
            notify_blood_request_opened(instance)
    
    # If request is fulfilled, notify the requester
    elif instance.status == "fulfilled" and instance.fulfilled_at:
        notify_request_fulfilled(instance)
