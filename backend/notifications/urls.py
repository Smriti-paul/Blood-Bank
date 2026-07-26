from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import NotificationViewSet, notification_test

router = DefaultRouter()
router.register(r"notifications", NotificationViewSet, basename="notification")

urlpatterns = [
    path("test/", notification_test, name="notification-test"),
    path("", include(router.urls)),
]
