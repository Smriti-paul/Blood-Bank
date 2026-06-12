from django.test import TestCase
from rest_framework import status
from rest_framework.test import APITestCase

from requests.models import BloodInventory, BloodRequest
from users.models import User


class BloodRequestApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="test@example.com", password="StrongPass123")
        self.client.force_authenticate(user=self.user)

    def test_blood_availability_returns_all_groups(self):
        BloodInventory.objects.create(group="O-", units=5)
        response = self.client.get("/api/requests/blood-availability/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertGreaterEqual(len(response.data["results"]), 8)

    def test_create_and_list_blood_request(self):
        payload = {
            "blood_group": "A+",
            "units": 2,
            "patient_name": "John Doe",
            "contact_phone": "+880100000000",
            "location": "Dhaka Medical College",
            "notes": "Urgent",
        }
        create_response = self.client.post("/api/requests/blood-requests/", payload, format="json")

        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(BloodRequest.objects.count(), 1)

        list_response = self.client.get("/api/requests/blood-requests/")
        self.assertEqual(list_response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_response.data), 1)