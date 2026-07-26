from decimal import Decimal

from django.contrib.gis.geos import Point
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from accounts.models import User

from .models import Gig


class GigRetrieveViewTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="gig-owner",
            email="gig-owner@example.com",
            password="password123",
        )
        self.profile = self.user.profile
        self.profile.first_name = "Jane"
        self.profile.last_name = "Doe"
        self.profile.bio = "Experienced designer"
        self.profile.save()
        self.user.location = Point(-73.9857, 40.7484, srid=4326)
        self.user.save()
        self.talent = self.profile.talentprofile
        self.gig = Gig.objects.create(
            talent=self.talent,
            name="Logo Design",
            description="A professional logo design service.",
            price=Decimal("125.00"),
        )

    def test_retrieve_includes_talent_profile_information(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get(
            f"/api/gigs/retrieve/{self.gig.id}/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["talent"], self.talent.id)
        self.assertEqual(
            response.data["talent_info"],
            {
                "first_name": "Jane",
                "last_name": "Doe",
                "bio": "Experienced designer",
                "profile_pic": None,
                "location": {
                    "type": "Point",
                    "coordinates": [-73.9857, 40.7484],
                },
            },
        )
        self.assertEqual(response.data["name"], self.gig.name)

    def test_retrieve_allows_nullable_profile_fields(self):
        self.profile.first_name = None
        self.profile.last_name = None
        self.profile.bio = None
        self.profile.save()
        self.client.force_authenticate(user=self.user)

        response = self.client.get(
            f"/api/gigs/retrieve/{self.gig.id}/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data["talent_info"],
            {
                "first_name": None,
                "last_name": None,
                "bio": None,
                "profile_pic": None,
                "location": {
                    "type": "Point",
                    "coordinates": [-73.9857, 40.7484],
                },
            },
        )

    def test_retrieve_requires_authentication(self):
        response = self.client.get(
            f"/api/gigs/retrieve/{self.gig.id}/"
        )

        self.assertIn(
            response.status_code,
            (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN),
        )

    def test_retrieve_returns_not_found_for_missing_gig(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get(
            "/api/gigs/retrieve/00000000-0000-0000-0000-000000000000/"
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
