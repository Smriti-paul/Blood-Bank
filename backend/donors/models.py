from django.conf import settings
from django.db import models


class DonorProfile(models.Model):
    """Extended profile for blood donors with location and availability"""
    
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="donor_profile",
    )
    
    # Location info
    latitude = models.FloatField(null=True, blank=True, help_text="Donor's latitude")
    longitude = models.FloatField(null=True, blank=True, help_text="Donor's longitude")
    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    
    # Availability
    is_available = models.BooleanField(default=True, help_text="Is donor available to donate")
    last_donation_date = models.DateField(null=True, blank=True)
    
    # Verification
    is_verified = models.BooleanField(default=False)
    
    # Rating
    rating = models.FloatField(default=5.0, help_text="Donor rating (1-5)")
    total_donations = models.PositiveIntegerField(default=0)
    
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Donor: {self.user.email}"
    
    class Meta:
        verbose_name = "Donor Profile"
        verbose_name_plural = "Donor Profiles"

