from rest_framework import serializers
from .models import DonorProfile
from users.serializers import UserProfileSerializer


class DonorProfileSerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source='user.email', read_only=True)
    first_name = serializers.CharField(source='user.first_name', read_only=True)
    last_name = serializers.CharField(source='user.last_name', read_only=True)
    phone_number = serializers.SerializerMethodField()
    blood_group = serializers.SerializerMethodField()
    distance_km = serializers.SerializerMethodField()
    
    class Meta:
        model = DonorProfile
        fields = [
            'id',
            'user_email',
            'first_name',
            'last_name',
            'phone_number',
            'blood_group',
            'latitude',
            'longitude',
            'address',
            'city',
            'is_available',
            'is_verified',
            'rating',
            'total_donations',
            'last_donation_date',
            'distance_km',
        ]
        read_only_fields = [
            'id',
            'user_email',
            'first_name',
            'last_name',
            'total_donations',
        ]
    
    def get_phone_number(self, obj):
        return obj.user.profile.phone_number if hasattr(obj.user, 'profile') else None
    
    def get_blood_group(self, obj):
        return obj.user.profile.role if hasattr(obj.user, 'profile') else None
    
    def get_distance_km(self, obj):
        """Calculate distance if user location is provided in context"""
        request = self.context.get('request')
        if request and hasattr(request, 'user_latitude') and hasattr(request, 'user_longitude'):
            distance = calculate_distance(
                request.user_latitude,
                request.user_longitude,
                obj.latitude,
                obj.longitude
            )
            return round(distance, 2)
        return None


def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two coordinates in km using Haversine formula"""
    from math import radians, cos, sin, asin, sqrt
    
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    r = 6371
    return c * r
