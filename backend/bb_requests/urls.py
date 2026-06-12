from django.urls import path

from .views import (
    BloodAvailabilityView,
    BloodRequestDetailView,
    BloodRequestListCreateView,
    FulfillBloodRequestView,
    OpenBloodRequestListView,
    RecentActivityView,
)

urlpatterns = [
    path("blood-availability/", BloodAvailabilityView.as_view(), name="blood-availability"),
    path("open-requests/", OpenBloodRequestListView.as_view(), name="open-requests"),
    path("blood-requests/", BloodRequestListCreateView.as_view(), name="blood-request-list"),
    path("blood-requests/<int:pk>/", BloodRequestDetailView.as_view(), name="blood-request-detail"),
    path("blood-requests/<int:pk>/fulfill/", FulfillBloodRequestView.as_view(), name="blood-request-fulfill"),
    path("recent-activity/", RecentActivityView.as_view(), name="recent-activity"),
]