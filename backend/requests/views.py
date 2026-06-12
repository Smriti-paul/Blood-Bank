from django.shortcuts import render
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import BloodInventory, BloodRequest
from .serializers import BloodRequestSerializer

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