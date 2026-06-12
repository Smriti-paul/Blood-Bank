from django.urls import path

from .views import BloodAvailabilityView, BloodRequestDetailView, BloodRequestListCreateView

urlpatterns = [
    path("blood-availability/", BloodAvailabilityView.as_view(), name="blood-availability"),
    path("blood-requests/", BloodRequestListCreateView.as_view(), name="blood-request-list"),
    path("blood-requests/<int:pk>/", BloodRequestDetailView.as_view(), name="blood-request-detail"),
]