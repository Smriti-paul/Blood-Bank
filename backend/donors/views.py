from django.db.models import F, FloatField, Q
from django.db.models.functions import ACos, Cos, Radians, Sin
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from users.models import UserProfile
from .models import DonorProfile
from .serializers import DonorProfileSerializer, calculate_distance


class NearbyDonorsView(APIView):
    """Find nearby blood donors based on receiver's location"""
    
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """
        Get nearby donors
        Query params:
        - latitude: user's latitude
        - longitude: user's longitude
        - radius: search radius in km (default 10)
        - blood_type: filter by blood type (optional)
        """
        try:
            latitude = float(request.query_params.get('latitude'))
            longitude = float(request.query_params.get('longitude'))
            radius = float(request.query_params.get('radius', 10))  # Default 10km
            blood_type = request.query_params.get('blood_type')
            
            # Get all donors with valid locations
            donors = DonorProfile.objects.filter(
                latitude__isnull=False,
                longitude__isnull=False,
                is_available=True,
            ).select_related('user', 'user__profile')
            
            # Filter by blood type if specified
            if blood_type:
                donors = donors.filter(user__profile__blood_type=blood_type)
            
            # Calculate distances and filter by radius
            nearby_donors = []
            for donor in donors:
                distance = calculate_distance(
                    latitude,
                    longitude,
                    donor.latitude,
                    donor.longitude
                )
                
                if distance <= radius:
                    # Add distance to serializer context
                    serializer_context = {'request': request}
                    serializer_context['distance'] = distance
                    
                    donor_data = DonorProfileSerializer(
                        donor,
                        context=serializer_context
                    ).data
                    donor_data['distance_km'] = round(distance, 2)
                    nearby_donors.append(donor_data)
            
            # Sort by distance
            nearby_donors.sort(key=lambda x: x['distance_km'])
            
            return Response({
                'count': len(nearby_donors),
                'search_params': {
                    'latitude': latitude,
                    'longitude': longitude,
                    'radius_km': radius,
                    'blood_type': blood_type,
                },
                'donors': nearby_donors,
            })
        
        except (ValueError, TypeError) as e:
            return Response(
                {'error': f'Invalid parameters: {str(e)}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response(
                {'error': f'An error occurred: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class DonorProfileViewSet(viewsets.ModelViewSet):
    """ViewSet for donor profiles"""
    
    permission_classes = [IsAuthenticated]
    serializer_class = DonorProfileSerializer
    queryset = DonorProfile.objects.all()
    
    def get_queryset(self):
        """Get donor's own profile"""
        return DonorProfile.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def my_profile(self, request):
        """Get current user's donor profile"""
        try:
            donor_profile = DonorProfile.objects.get(user=request.user)
            serializer = self.get_serializer(donor_profile)
            return Response(serializer.data)
        except DonorProfile.DoesNotExist:
            return Response(
                {'error': 'Donor profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['patch'])
    def update_location(self, request):
        """Update donor's current location"""
        try:
            donor_profile = DonorProfile.objects.get(user=request.user)
            latitude = request.data.get('latitude')
            longitude = request.data.get('longitude')
            address = request.data.get('address')
            city = request.data.get('city')
            
            if latitude is not None:
                donor_profile.latitude = float(latitude)
            if longitude is not None:
                donor_profile.longitude = float(longitude)
            if address:
                donor_profile.address = address
            if city:
                donor_profile.city = city
            
            donor_profile.save()
            
            serializer = self.get_serializer(donor_profile)
            return Response(serializer.data)
        except DonorProfile.DoesNotExist:
            return Response(
                {'error': 'Donor profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['patch'])
    def update_availability(self, request):
        """Update donor availability status"""
        try:
            donor_profile = DonorProfile.objects.get(user=request.user)
            is_available = request.data.get('is_available')
            
            if is_available is not None:
                donor_profile.is_available = bool(is_available)
                donor_profile.save()
            
            serializer = self.get_serializer(donor_profile)
            return Response(serializer.data)
        except DonorProfile.DoesNotExist:
            return Response(
                {'error': 'Donor profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )

