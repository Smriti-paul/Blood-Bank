from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import UserProfile

class AuthApiTests(APITestCase):
    def setUp(self):
        self.register_url = reverse("auth-register")
        self.login_url = reverse("auth-login")

    def test_register_creates_user_and_profile(self):
        payload = {
            "email": "test@example.com",
            "password": "StrongPass123",
            "first_name": "Test",
            "last_name": "User",
            "phone_number": "+880123456789",
            "role": "Donor",
        }
        response = self.client.post(self.register_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertIn("user", response.data)
        self.assertTrue(UserProfile.objects.filter(phone_number=payload["phone_number"]).exists())

    def test_login_with_phone_or_email(self):
        payload = {
            "email": "login@example.com",
            "password": "StrongPass123",
            "first_name": "Login",
            "last_name": "User",
            "phone_number": "+880199999999",
            "role": "receiver",
        }
        register_response = self.client.post(self.register_url, payload, format="json")
        self.assertEqual(register_response.status_code, status.HTTP_201_CREATED)

        phone_login = {
            "email_or_phone": payload["phone_number"],
            "password": payload["password"],
        }
        phone_response = self.client.post(self.login_url, phone_login, format="json")
        self.assertEqual(phone_response.status_code, status.HTTP_200_OK)
        self.assertIn("access", phone_response.data)
        self.assertIn("refresh", phone_response.data)

        email_login = {
            "email_or_phone": payload["email"],
            "password": payload["password"],
        }
        email_response = self.client.post(self.login_url, email_login, format="json")
        self.assertEqual(email_response.status_code, status.HTTP_200_OK)
        self.assertIn("access", email_response.data)
        self.assertIn("refresh", email_response.data)