from django.contrib.auth import authenticate
from django.db import transaction
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from bb_requests.models import BloodInventory

from .models import User, UserProfile
from donors.models import DonorProfile


def normalize_phone(value: str) -> str:
    return value.replace(" ", "").replace("-", "").replace("(", "").replace(")", "")


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(min_length=8, write_only=True)
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    phone_number = serializers.CharField(max_length=20)
    role = serializers.ChoiceField(choices=UserProfile.Role.choices)
    latitude = serializers.FloatField(required=False, allow_null=True)
    longitude = serializers.FloatField(required=False, allow_null=True)
    address = serializers.CharField(max_length=255, required=False, allow_blank=True, default="")
    city = serializers.CharField(max_length=100, required=False, allow_blank=True, default="")
    blood_group = serializers.ChoiceField(
        choices=BloodInventory.BloodGroup.choices,
        required=False,
        allow_blank=True,
        allow_null=True,
    )

    def validate_email(self, value: str) -> str:
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Email already exists")
        return value

    def validate_phone_number(self, value: str) -> str:
        normalized = normalize_phone(value)
        if UserProfile.objects.filter(phone_number=normalized).exists():
            raise serializers.ValidationError("Phone number already exists")
        return normalized

    def validate_role(self, value: str) -> str:
        normalized = value.strip().lower()
        if normalized in UserProfile.Role.values:
            return normalized
        for key, label in UserProfile.Role.choices:
            if normalized == label.lower():
                return key
        raise serializers.ValidationError("Invalid role")
    
    def validate(self, attrs):
        role = attrs.get("role")
        latitude = attrs.get("latitude")
        longitude = attrs.get("longitude")

        if role == UserProfile.Role.DONOR:
            if latitude is None or longitude is None:
                raise serializers.ValidationError(
                    {"location": "Latitude and longitude are required for donors."}
                )
            if not (-90 <= latitude <= 90):
                raise serializers.ValidationError({"latitude": "Invalid latitude."})
            if not (-180 <= longitude <= 180):
                raise serializers.ValidationError({"longitude": "Invalid longitude."})

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        role = validated_data.pop("role")
        phone_number = validated_data.pop("phone_number")
        blood_group = validated_data.pop("blood_group", None) or None
        latitude = validated_data.pop("latitude", None)
        longitude = validated_data.pop("longitude", None)
        address = validated_data.pop("address", "") or ""
        city = validated_data.pop("city", "") or ""
        password = validated_data.pop("password")

        user = User.objects.create_user(password=password, **validated_data)
        UserProfile.objects.create(
            user=user,
            phone_number=phone_number,
            role=role,
            blood_group=blood_group,
        )

        if role == UserProfile.Role.DONOR:
            DonorProfile.objects.create(
                user=user,
                latitude=latitude,
                longitude=longitude,
                address=address,
                city=city,
                is_available=True,
            )

        return user


class LoginSerializer(serializers.Serializer):
    email_or_phone = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        identifier = attrs.get("email_or_phone", "").strip()
        password = attrs.get("password", "")

        if not identifier or not password:
            raise serializers.ValidationError("Email/phone and password are required")

        if "@" in identifier:
            user = authenticate(email=identifier, password=password)
        else:
            normalized_phone = normalize_phone(identifier)
            profile = None
            try:
                profile = UserProfile.objects.select_related("user").get(phone_number=normalized_phone)
            except UserProfile.DoesNotExist:
                try:
                    profile = UserProfile.objects.select_related("user").get(phone_number=identifier)
                except UserProfile.DoesNotExist:
                    raise serializers.ValidationError("Invalid credentials")
            user = authenticate(email=profile.user.email, password=password)

        if not user:
            raise serializers.ValidationError("Invalid credentials")
        if not user.is_active:
            raise serializers.ValidationError("User account is disabled")

        attrs["user"] = user
        return attrs


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    username_field = "email"
    email = serializers.EmailField(required=False)
    email_or_phone = serializers.CharField(required=False)

    def validate(self, attrs):
        identifier = (attrs.get("email_or_phone") or attrs.get("email") or "").strip()
        password = attrs.get("password") or ""

        if not identifier:
            raise serializers.ValidationError("Email or phone is required")
        if not password:
            raise serializers.ValidationError("Password is required")

        login_serializer = LoginSerializer(
            data={"email_or_phone": identifier, "password": password}
        )
        login_serializer.is_valid(raise_exception=True)
        self.user = login_serializer.validated_data["user"]

        data = super().validate({"email": self.user.email, "password": password})
        profile = getattr(self.user, "profile", None)
        request = self.context.get("request")
        profile_photo_url = None
        if profile and profile.profile_photo:
            profile_photo_url = (
                request.build_absolute_uri(profile.profile_photo.url)
                if request is not None
                else profile.profile_photo.url
            )
        data["user"] = {
            "id": self.user.id,
            "email": self.user.email,
            "first_name": self.user.first_name,
            "last_name": self.user.last_name,
            "phone_number": profile.phone_number if profile else None,
            "role": profile.role if profile else None,
            "profile_photo_url": profile_photo_url,
            "id_document": (profile.id_document.name.split("/")[-1]
                             if profile and profile.id_document
                             else None),
        }
        return data


class UserProfileSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source="user.email")
    first_name = serializers.CharField(source="user.first_name", read_only=True)
    last_name = serializers.CharField(source="user.last_name", read_only=True)
    blood_group = serializers.ChoiceField(choices=BloodInventory.BloodGroup.choices, required=False, allow_blank=True, allow_null=True)
    profile_photo = serializers.FileField(write_only=True, required=False, allow_null=True)
    profile_photo_name = serializers.SerializerMethodField()
    profile_photo_url = serializers.SerializerMethodField()
    id_document = serializers.FileField(write_only=True, required=False, allow_null=True)
    id_document_name = serializers.SerializerMethodField()
    id_document_url = serializers.SerializerMethodField()
    latitude = serializers.SerializerMethodField()
    longitude = serializers.SerializerMethodField()
    address = serializers.SerializerMethodField()
    city = serializers.SerializerMethodField()

    class Meta:
        model = UserProfile
        fields = [
            "email",
            "first_name",
            "last_name",
            "phone_number",
            "blood_group",
            "role",
            "profile_photo",
            "profile_photo_name",
            "profile_photo_url",
            "id_document",
            "id_document_name",
            "id_document_url",
            "latitude",
            "longitude",
            "address",
            "city",
        ]
        read_only_fields = [
            "first_name",
            "last_name",
            "role",
            "profile_photo_name",
            "profile_photo_url",
            "id_document_name",
            "id_document_url",
            "latitude",
            "longitude",
            "address",
            "city",
        ]

    def get_profile_photo_name(self, obj):
        if not obj.profile_photo:
            return None
        return obj.profile_photo.name.split("/")[-1]

    def get_profile_photo_url(self, obj):
        request = self.context.get("request")
        if not obj.profile_photo:
            return None
        if request is None:
            return obj.profile_photo.url
        return request.build_absolute_uri(obj.profile_photo.url)

    def get_id_document_name(self, obj):
        if not obj.id_document:
            return None
        return obj.id_document.name.split("/")[-1]

    def get_id_document_url(self, obj):
        request = self.context.get("request")
        if not obj.id_document:
            return None
        if request is None:
            return obj.id_document.url
        return request.build_absolute_uri(obj.id_document.url)

    def _get_donor_profile(self, obj):
        return getattr(obj.user, "donor_profile", None)

    def get_latitude(self, obj):
        donor = self._get_donor_profile(obj)
        return donor.latitude if donor else None

    def get_longitude(self, obj):
        donor = self._get_donor_profile(obj)
        return donor.longitude if donor else None

    def get_address(self, obj):
        donor = self._get_donor_profile(obj)
        return donor.address if donor else None

    def get_city(self, obj):
        donor = self._get_donor_profile(obj)
        return donor.city if donor else None

    def validate_phone_number(self, value: str) -> str:
        normalized = normalize_phone(value)
        if UserProfile.objects.filter(phone_number=normalized).exclude(pk=self.instance.pk).exists():
            raise serializers.ValidationError("Phone number already exists")
        return normalized

    def validate_blood_group(self, value):
        if value in (None, ""):
            return None
        return value

    def validate_email(self, value: str) -> str:
        normalized = value.strip().lower()
        if User.objects.filter(email__iexact=normalized).exclude(pk=self.instance.user_id).exists():
            raise serializers.ValidationError("Email already exists")
        return normalized

    def validate_id_document(self, value):
        if self.instance and self.instance.id_document:
            raise serializers.ValidationError("ID document is already locked")
        content_type = getattr(value, "content_type", "") or ""
        if content_type and content_type != "application/pdf":
            raise serializers.ValidationError("ID document must be a PDF file")
        return value

    def validate_profile_photo(self, value):
        content_type = getattr(value, "content_type", "") or ""
        if content_type and not content_type.startswith("image/"):
            raise serializers.ValidationError("Profile photo must be an image")
        return value

    def update(self, instance, validated_data):
        user_data = validated_data.pop("user", {})
        email = user_data.get("email")
        if email:
            instance.user.email = email
            instance.user.save(update_fields=["email"])

        phone_number = validated_data.get("phone_number")
        if phone_number is not None:
            instance.phone_number = phone_number

        if "blood_group" in validated_data:
            instance.blood_group = validated_data["blood_group"] or None

        if "id_document" in validated_data and not instance.id_document:
            instance.id_document = validated_data["id_document"]

        if "profile_photo" in validated_data:
            instance.profile_photo = validated_data["profile_photo"]

        instance.save()
        return instance