from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DonorProfileViewSet, NearbyDonorsView

router = DefaultRouter()
router.register(r'profiles', DonorProfileViewSet, basename='donor-profile')

urlpatterns = [
    path('nearby/', NearbyDonorsView.as_view(), name='nearby-donors'),
    path('', include(router.urls)),
]
