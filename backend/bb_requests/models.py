from django.conf import settings
from django.db import models


class BloodInventory(models.Model):
    class BloodGroup(models.TextChoices):
        O_NEG = "O-", "O-"
        O_POS = "O+", "O+"
        A_NEG = "A-", "A-"
        A_POS = "A+", "A+"
        B_NEG = "B-", "B-"
        B_POS = "B+", "B+"
        AB_NEG = "AB-", "AB-"
        AB_POS = "AB+", "AB+"

    group = models.CharField(max_length=3, choices=BloodGroup.choices, unique=True)
    units = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.group} ({self.units} units)"


class BloodRequest(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Open"
        FULFILLED = "fulfilled", "Fulfilled"
        CANCELLED = "cancelled", "Cancelled"

    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="blood_requests",
    )
    fulfilled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="fulfilled_requests",
        null=True,
        blank=True,
    )
    blood_group = models.CharField(max_length=3, choices=BloodInventory.BloodGroup.choices)
    units = models.PositiveSmallIntegerField(default=1)
    patient_name = models.CharField(max_length=120)
    contact_phone = models.CharField(max_length=20)
    location = models.CharField(max_length=255)
    notes = models.TextField(blank=True)
    needed_by = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    fulfilled_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.blood_group} · {self.units} unit(s) · {self.get_status_display()}"