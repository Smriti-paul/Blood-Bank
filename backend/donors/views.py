from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from bb_requests.models import BloodInventory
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
            radius = float(request.query_params.get('radius', 10))
            blood_type = request.query_params.get('blood_type')

            valid_groups = {choice for choice, _ in BloodInventory.BloodGroup.choices}
            normalized_blood_type = blood_type.strip().upper() if blood_type else None
            if normalized_blood_type and normalized_blood_type not in valid_groups:
                return Response(
                    {
                        'error': 'Invalid blood type.',
                        'allowed_values': sorted(valid_groups),
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if radius <= 0:
                return Response(
                    {'error': 'Radius must be greater than 0.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            
            donors = DonorProfile.objects.filter(
                latitude__isnull=False,
                longitude__isnull=False,
                user__profile__role='donor',
                is_available=True,
            ).select_related('user', 'user__profile')

            if normalized_blood_type:
                donors = donors.filter(user__profile__blood_group=normalized_blood_type)

            nearby_donors = []
            for donor in donors:
                if donor.latitude is None or donor.longitude is None:
                    continue

                distance = calculate_distance(
                    latitude,
                    longitude,
                    donor.latitude,
                    donor.longitude
                )
                
                if distance <= radius:
                    donor_data = DonorProfileSerializer(
                        donor,
                        context={'request': request}
                    ).data
                    donor_data['distance_km'] = round(distance, 2)
                    nearby_donors.append(donor_data)

            nearby_donors.sort(key=lambda x: x['distance_km'])
            
            return Response({
                'count': len(nearby_donors),
                'search_params': {
                    'latitude': latitude,
                    'longitude': longitude,
                    'radius_km': radius,
                    'blood_type': normalized_blood_type,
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
        from users.models import UserProfile

        try:
            profile = request.user.profile
        except UserProfile.DoesNotExist:
            return Response(
                {'error': 'User profile not found'},
                status=status.HTTP_404_NOT_FOUND,
            )

        if profile.role != UserProfile.Role.DONOR:
            return Response(
                {'error': 'Only donors can update location'},
                status=status.HTTP_403_FORBIDDEN,
            )

        donor_profile, _created = DonorProfile.objects.get_or_create(
            user=request.user,
            defaults={'is_available': True},
        )

        latitude = request.data.get('latitude')
        longitude = request.data.get('longitude')
        address = request.data.get('address')
        city = request.data.get('city')

        if latitude is not None:
            donor_profile.latitude = float(latitude)
        if longitude is not None:
            donor_profile.longitude = float(longitude)
        if address is not None:
            donor_profile.address = address
        if city is not None:
            donor_profile.city = city

        donor_profile.save()

        serializer = self.get_serializer(donor_profile)
        return Response(serializer.data)
    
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

