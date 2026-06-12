from datetime import timedelta

from django.utils import timezone
from rest_framework.generics import ListAPIView, ListCreateAPIView, RetrieveUpdateAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import BloodInventory, BloodRequest
from .serializers import (
    BloodRequestSerializer,
    DonationCooldownSerializer,
    DonationHistorySerializer,
    RecentActivitySerializer,
)
from users.models import UserProfile

# Create your views here.


class BloodAvailabilityView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        inventory = BloodInventory.objects.all()
        units_by_group = {item.group: item.units for item in inventory}
        results = [
            {"group": group, "units": units_by_group.get(group, 0)}
            for group, _label in BloodInventory.BloodGroup.choices
        ]
        return Response({"results": results})


class FulfillBloodRequestView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk, *args, **kwargs):
        try:
            profile = request.user.profile
        except UserProfile.DoesNotExist:
            return Response({"detail": "User profile not found."}, status=400)

        if profile.role != UserProfile.Role.DONOR:
            return Response({"detail": "Only donors can fulfill requests."}, status=403)

        try:
            blood_request = BloodRequest.objects.get(pk=pk)
        except BloodRequest.DoesNotExist:
            return Response({"detail": "Request not found."}, status=404)

        if blood_request.status == BloodRequest.Status.FULFILLED:
            return Response({"detail": "This request is already fulfilled."}, status=400)

        blood_request.status = BloodRequest.Status.FULFILLED
        blood_request.fulfilled_by = request.user
        blood_request.fulfilled_at = timezone.now()
        blood_request.save(update_fields=["status", "fulfilled_by", "fulfilled_at", "updated_at"])
        serializer = BloodRequestSerializer(blood_request)
        return Response(serializer.data)


class OpenBloodRequestListView(ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = BloodRequestSerializer

    def get_queryset(self):
        return BloodRequest.objects.filter(status=BloodRequest.Status.OPEN).order_by("-created_at")


class BloodRequestListCreateView(ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = BloodRequestSerializer

    def get_queryset(self):
        return BloodRequest.objects.filter(requester=self.request.user).order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(requester=self.request.user)


class BloodRequestDetailView(RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = BloodRequestSerializer

    def get_queryset(self):
        return BloodRequest.objects.filter(requester=self.request.user)


class RecentActivityView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        try:
            profile = request.user.profile
            is_donor = profile.role == UserProfile.Role.DONOR
        except UserProfile.DoesNotExist:
            is_donor = False

        if is_donor:
            # Donors see open blood requests they can fulfill
            recent_requests = BloodRequest.objects.filter(
                status=BloodRequest.Status.OPEN
            ).order_by("-created_at")[:10]
            # Donors see their fulfilled donations
            fulfilled_requests = BloodRequest.objects.filter(
                status=BloodRequest.Status.FULFILLED,
                fulfilled_by=request.user,
            ).order_by("-fulfilled_at")[:5]
        else:
            # Receivers see their own blood requests
            recent_requests = BloodRequest.objects.filter(
                requester=request.user
            ).order_by("-created_at")[:10]
            # Receivers see their own blood request history (all their requests)
            fulfilled_requests = BloodRequest.objects.filter(
                requester=request.user
            ).order_by("-updated_at")[:5]

        recent_activity = []
        for blood_request in recent_requests:
            if is_donor:
                # For donors: show open requests they can fulfill
                recent_activity.append(
                    {
                        "id": f"request-{blood_request.pk}-open",
                        "icon": "bell",
                        "iconBg": "bg-red-100",
                        "title": f"{blood_request.blood_group} blood needed",
                        "desc": f"{blood_request.units} unit(s) at {blood_request.location}",
                        "time": timezone.localtime(blood_request.created_at).strftime("%b %d, %I:%M %p"),
                        "unread": True,
                    }
                )
            else:
                # For receivers: show their own requests with status
                status_icon = "clock" if blood_request.status == BloodRequest.Status.OPEN else "check-circle"
                status_bg = "bg-amber-100" if blood_request.status == BloodRequest.Status.OPEN else "bg-green-100"
                status_title = "Your request is open" if blood_request.status == BloodRequest.Status.OPEN else "Your request fulfilled"
                recent_activity.append(
                    {
                        "id": f"request-{blood_request.pk}-status",
                        "icon": status_icon,
                        "iconBg": status_bg,
                        "title": f"{blood_request.blood_group}: {status_title}",
                        "desc": f"{blood_request.units} unit(s) at {blood_request.location}",
                        "time": timezone.localtime(blood_request.updated_at).strftime("%b %d, %I:%M %p"),
                        "unread": False,
                    }
                )

        if is_donor:
            # Donors see their donation history (fulfilled requests where they donated)
            donation_history = [
                {
                    "id": blood_request.pk,
                    "hospital": blood_request.location,
                    "date": timezone.localtime(blood_request.fulfilled_at or blood_request.updated_at).strftime("%B %d, %Y"),
                    "group": blood_request.blood_group,
                    "units": blood_request.units,
                }
                for blood_request in fulfilled_requests
            ]
        else:
            # Receivers see their blood request history
            donation_history = [
                {
                    "id": blood_request.pk,
                    "hospital": blood_request.location,
                    "date": timezone.localtime(blood_request.created_at).strftime("%B %d, %Y"),
                    "group": blood_request.blood_group,
                    "units": blood_request.units,
                }
                for blood_request in fulfilled_requests
            ]

        last_donation = BloodRequest.objects.filter(
            status=BloodRequest.Status.FULFILLED,
            fulfilled_by=request.user,
            fulfilled_at__isnull=False,
        ).order_by("-fulfilled_at").first()

        last_donation_at = last_donation.fulfilled_at if last_donation else None
        next_eligible_at = last_donation_at + timedelta(days=180) if last_donation_at else None
        now = timezone.now()
        if next_eligible_at is None:
            days_remaining = 0
            can_donate = True
        else:
            remaining = next_eligible_at - now
            days_remaining = max(0, remaining.days + (1 if remaining.seconds > 0 else 0))
            can_donate = remaining.total_seconds() <= 0

        cooldown_payload = {
            "last_donation_at": last_donation_at,
            "next_eligible_at": next_eligible_at,
            "days_remaining": days_remaining,
            "can_donate": can_donate,
        }

        recent_activity_serializer = RecentActivitySerializer(recent_activity, many=True)
        donation_history_serializer = DonationHistorySerializer(donation_history, many=True)
        cooldown_serializer = DonationCooldownSerializer(cooldown_payload)

        return Response(
            {
                "recent_activity": recent_activity_serializer.data,
                "donation_history": donation_history_serializer.data,
                "donation_cooldown": cooldown_serializer.data,
            }
        )