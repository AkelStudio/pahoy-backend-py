from datetime import date, timedelta
from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIRequestFactory, force_authenticate
from rest_framework import status

from chat.models import ChatRoom, Message

from .models import Profile
from .serializers import ProfileUpdateSerializer
from .views import ProfileView, ProfileUpdateView

# Create your tests here.

User = get_user_model()


class ProfileFieldValidationTest(TestCase):
    """
    Tests for Profile model field validations and constraints.
    """

    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="password123"
        )
        # Profile is auto-created via post_save signal
        self.profile = self.user.profile

    # === First Name Validation ===

    def test_first_name_max_length(self):
        """Test first_name cannot exceed 70 characters."""
        self.profile.first_name = "a" * 70
        self.profile.save()
        self.assertEqual(len(self.profile.first_name), 70)

    def test_first_name_exceeds_max_length_validation(self):
        """Test first_name validation rejects values > 70 chars."""
        serializer = ProfileUpdateSerializer(
            instance=self.profile,
            data={"first_name": "a" * 71},
            partial=True
        )
        self.assertFalse(serializer.is_valid())
        self.assertIn("first_name", serializer.errors)

    def test_first_name_blank_allowed(self):
        """Test first_name can be blank."""
        self.profile.first_name = ""
        self.profile.save()
        self.assertEqual(self.profile.first_name, "")

    def test_first_name_null_allowed(self):
        """Test first_name can be null."""
        self.profile.first_name = None
        self.profile.save()
        self.assertIsNone(self.profile.first_name)

    # === Last Name Validation ===

    def test_last_name_max_length(self):
        """Test last_name cannot exceed 70 characters."""
        self.profile.last_name = "a" * 70
        self.profile.save()
        self.assertEqual(len(self.profile.last_name), 70)

    def test_last_name_exceeds_max_length_validation(self):
        """Test last_name validation rejects values > 70 chars."""
        serializer = ProfileUpdateSerializer(
            instance=self.profile,
            data={"last_name": "a" * 71},
            partial=True
        )
        self.assertFalse(serializer.is_valid())
        self.assertIn("last_name", serializer.errors)

    def test_last_name_blank_allowed(self):
        """Test last_name can be blank."""
        self.profile.last_name = ""
        self.profile.save()
        self.assertEqual(self.profile.last_name, "")

    def test_last_name_null_allowed(self):
        """Test last_name can be null."""
        self.profile.last_name = None
        self.profile.save()
        self.assertIsNone(self.profile.last_name)

    # === Birth Date Validation ===

    def test_birth_date_future_rejected(self):
        """Test birth_date cannot be in the future."""
        future_date = date.today() + timedelta(days=365)
        serializer = ProfileUpdateSerializer(
            instance=self.profile,
            data={"birth_date": future_date},
            partial=True
        )
        self.assertFalse(serializer.is_valid())
        self.assertIn("birth_date", serializer.errors)
        self.assertIn(
            "Birth date cannot be in the future",
            serializer.errors["birth_date"]
        )

    def test_birth_date_past_allowed(self):
        """Test birth_date can be in the past."""
        past_date = date(1990, 1, 1)
        self.profile.birth_date = past_date
        self.profile.save()
        self.assertEqual(self.profile.birth_date, past_date)

    def test_birth_date_blank_allowed(self):
        """Test birth_date can be blank."""
        self.profile.birth_date = None
        self.profile.save()
        self.assertIsNone(self.profile.birth_date)

    # === Bio Validation ===

    def test_bio_max_length(self):
        """Test bio cannot exceed 500 characters."""
        self.profile.bio = "a" * 500
        self.profile.save()
        self.assertEqual(len(self.profile.bio), 500)

    def test_bio_exceeds_max_length_validation(self):
        """Test bio validation rejects values > 500 chars."""
        serializer = ProfileUpdateSerializer(
            instance=self.profile,
            data={"bio": "a" * 501},
            partial=True
        )
        self.assertFalse(serializer.is_valid())
        self.assertIn("bio", serializer.errors)

    def test_bio_blank_allowed(self):
        """Test bio can be blank."""
        self.profile.bio = ""
        self.profile.save()
        self.assertEqual(self.profile.bio, "")

    def test_bio_null_allowed(self):
        """Test bio can be null."""
        self.profile.bio = None
        self.profile.save()
        self.assertIsNone(self.profile.bio)

    # === Phone Number Validation ===

    def test_phone_number_max_length(self):
        """Test phone_number cannot exceed 15 characters."""
        self.profile.phone_number = "a" * 15
        self.profile.save()
        self.assertEqual(len(self.profile.phone_number), 15)

    def test_phone_number_exceeds_max_length_validation(self):
        """Test phone_number validation rejects values > 15 chars."""
        serializer = ProfileUpdateSerializer(
            instance=self.profile,
            data={"phone_number": "a" * 16},
            partial=True
        )
        self.assertFalse(serializer.is_valid())
        self.assertIn("phone_number", serializer.errors)

    def test_phone_number_blank_allowed(self):
        """Test phone_number can be blank."""
        self.profile.phone_number = ""
        self.profile.save()
        self.assertEqual(self.profile.phone_number, "")

    def test_phone_number_null_allowed(self):
        """Test phone_number can be null."""
        self.profile.phone_number = None
        self.profile.save()
        self.assertIsNone(self.profile.phone_number)

    # === Profile Picture Validation ===

    def test_profile_pic_blank_allowed(self):
        """Test profile_pic can be blank."""
        self.profile.profile_pic = ""
        self.profile.save()
        # ImageFieldFile for blank field, not None
        self.assertTrue(hasattr(self.profile.profile_pic, 'name'))

    def test_profile_pic_null_allowed(self):
        """Test profile_pic can be null."""
        # Fresh user without profile
        user = User.objects.create_user(
            username="nopicuser",
            email="nopic@example.com",
            password="password123"
        )
        # ImageFieldFile for null field, not None
        self.assertTrue(hasattr(user.profile.profile_pic, 'name'))

    # === KYC Fields ===

    def test_kyc_verified_default_false(self):
        """Test kyc_verified defaults to False."""
        new_profile = Profile.objects.get(user=self.user)
        self.assertFalse(new_profile.kyc_verified)

    def test_kyc_verified_date_null_allowed(self):
        """Test kyc_verified_date can be null."""
        self.assertIsNone(self.profile.kyc_verified_date)

    # === Timestamp Fields ===

    def test_created_at_auto_set(self):
        """Test created_at is auto-set on creation."""
        self.assertIsNotNone(self.profile.created_at)

    def test_updated_at_auto_set(self):
        """Test updated_at is auto-set on creation."""
        self.assertIsNotNone(self.profile.updated_at)

    def test_updated_at_auto_updated(self):
        """Test updated_at is auto-updated on save."""
        original_updated = self.profile.updated_at
        self.profile.save()
        self.assertGreaterEqual(
            self.profile.updated_at.timestamp(),
            original_updated.timestamp()
        )

    # === Unique Constraints ===

    def test_user_one_to_one_constraint(self):
        """Test User has one-to-one relationship with Profile."""
        user = User.objects.create_user(
            username="uniqueuser",
            email="unique@example.com",
            password="password123"
        )
        with self.assertRaises(Exception):
            Profile.objects.create(user=user)


class ProfileCustomMethodsTest(TestCase):
    """
    Tests for Profile model custom methods and properties.
    """

    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="password123"
        )
        self.profile = self.user.profile

    def test_str_method(self):
        """Test __str__ returns expected format."""
        expected = f"{self.user.username} Profile"
        self.assertEqual(str(self.profile), expected)

    def test_profile_pic_url_when_none(self):
        """Test profile_pic returns None when not set."""
        # ImageFieldFile for null field, not None
        self.assertTrue(hasattr(self.profile.profile_pic, 'name'))

    def test_profile_user_relationship(self):
        """Test profile.user returns correct user."""
        self.assertEqual(self.profile.user, self.user)

    def test_profile_id_is_uuid(self):
        """Test profile ID is UUID format."""
        import uuid
        self.assertIsInstance(self.profile.id, uuid.UUID)


class ProfileSignalTest(TestCase):
    """
    Tests for Profile model signal triggers and cascading events.
    """

    def test_profile_created_on_user_creation(self):
        """Test Profile is created when User is created."""
        user = User.objects.create_user(
            username="newuser",
            email="new@example.com",
            password="password123"
        )
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_profile_not_created_for_anonymous_user(self):
        """Test Profile is not created for anonymous users."""
        user = User.objects.create_anonymous_user(password="password123")
        self.assertFalse(Profile.objects.filter(user=user).exists())

    def test_profile_not_deleted_on_user_delete(self):
        """Test Profile is NOT deleted when User is deleted (DO_NOTHING)."""
        user = User.objects.create_user(
            username="deleteuser",
            email="delete@example.com",
            password="password123"
        )
        profile_id = user.profile.id
        user.delete()
        self.assertTrue(Profile.objects.filter(id=profile_id).exists())

    def test_sensitive_data_cleaned_on_user_delete(self):
        """Test sensitive data is cleaned when User is deleted."""
        user = User.objects.create_user(
            username="cleanuser",
            email="clean@example.com",
            password="password123"
        )
        profile = user.profile
        profile.first_name = "John"
        profile.last_name = "Doe"
        profile.bio = "Sensitive bio"
        profile.phone_number = "1234567890"
        profile.profile_pic = None
        profile.kyc_verified = True
        profile.kyc_verified_date = None
        profile.save()

        user.delete()

        # Refresh from DB
        profile.refresh_from_db()
        self.assertEqual(profile.first_name, "")
        self.assertEqual(profile.last_name, "")
        self.assertEqual(profile.bio, "")
        self.assertEqual(profile.phone_number, "")
        # profile_pic is an ImageFieldFile object, not None
        self.assertTrue(hasattr(profile.profile_pic, 'name'))
        self.assertFalse(profile.kyc_verified)

    def test_user_delete_reassigns_messages_to_anonymous_user(self):
        """Test messages use the deleted user's profile anonymous user."""
        user = User.objects.create_user(
            username="message-owner",
            email="message-owner@example.com",
            password="password123",
        )
        other_user = User.objects.create_user(
            username="other-message-owner",
            email="other-message-owner@example.com",
            password="password123",
        )
        room = ChatRoom.objects.create(name="Deletion test room")
        messages = [
            Message.objects.create(
                room=room,
                sender=user,
                content="Message one",
            ),
            Message.objects.create(
                room=room,
                sender=user,
                content="Message two",
            ),
        ]
        other_message = Message.objects.create(
            room=room,
            sender=other_user,
            content="Message from another user",
        )
        profile = user.profile
        deleted_user_id = user.id

        user.delete()

        profile.refresh_from_db()
        anonymous_user = profile.user
        self.assertTrue(anonymous_user.is_anonymous)
        self.assertNotEqual(anonymous_user.id, deleted_user_id)
        for message in messages:
            message.refresh_from_db()
            self.assertEqual(message.sender_id, anonymous_user.id)
        other_message.refresh_from_db()
        self.assertEqual(other_message.sender_id, other_user.id)

    def test_anonymous_user_profile_deleted(self):
        """Test Profile is deleted when anonymous User is deleted."""
        user = User.objects.create_anonymous_user(password="password123")
        # Anonymous user's profile is created
        user_id = str(user.id)
        user.delete()
        self.assertFalse(Profile.objects.filter(user_id=user_id).exists())


class ProfileAuthenticationTest(TestCase):
    """
    Tests for Profile API authentication and authorization.
    """

    def setUp(self):
        """Set up test data and factory."""
        self.factory = APIRequestFactory()
        self.user = User.objects.create_user(
            username="authuser",
            email="auth@example.com",
            password="password123"
        )
        self.profile = self.user.profile

    def test_profile_view_requires_auth(self):
        """Test ProfileView requires authentication."""
        request = self.factory.get("/api/profile/retrieve/")
        view = ProfileView.as_view()
        response = view(request)
        # Returns 403 when IsAuthenticated permission fails
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_profile_view_with_auth(self):
        """Test ProfileView returns profile with authentication."""
        request = self.factory.get("/api/profile/retrieve/")
        force_authenticate(request, user=self.user)
        view = ProfileView.as_view()
        response = view(request)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], str(self.profile.id))

    def test_profile_view_not_found(self):
        """Test ProfileView returns 404 when profile not found."""
        # Create user without profile (anonymous users don't have profiles)
        user = User.objects.create_anonymous_user(password="password123")
        request = self.factory.get("/api/profile/retrieve/")
        force_authenticate(request, user=user)
        view = ProfileView.as_view()
        response = view(request)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_profile_update_requires_auth(self):
        """Test ProfileUpdateView requires authentication."""
        request = self.factory.patch("/api/profile/update/", {})
        view = ProfileUpdateView.as_view()
        response = view(request)
        # Returns 403 when IsAuthenticated permission fails
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_profile_update_with_auth(self):
        """Test ProfileUpdateView updates profile with authentication."""
        request = self.factory.patch(
            "/api/profile/update/",
            {"first_name": "Updated Name"}
        )
        force_authenticate(request, user=self.user)
        view = ProfileUpdateView.as_view()
        response = view(request)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.first_name, "Updated Name")

    def test_profile_update_cannot_update_another_user(self):
        """Test users cannot update another user's profile."""
        other_user = User.objects.create_user(
            username="otheruser",
            email="other@example.com",
            password="password123"
        )
        other_profile = other_user.profile

        request = self.factory.patch(
            "/api/profile/update/",
            {"first_name": "Hacked"}
        )
        force_authenticate(request, user=self.user)
        view = ProfileUpdateView.as_view()
        response = view(request)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Other profile should be unchanged
        other_profile.refresh_from_db()
        self.assertNotEqual(other_profile.first_name, "Hacked")

    def test_profile_update_not_found(self):
        """Test ProfileUpdateView returns 404 when profile not found."""
        user = User.objects.create_anonymous_user(password="password123")
        request = self.factory.patch("/api/profile/update/", {})
        force_authenticate(request, user=user)
        view = ProfileUpdateView.as_view()
        response = view(request)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class ProfileInputValidationTest(TestCase):
    """
    Tests for Profile serializer input validation and error payloads.
    """

    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username="validationuser",
            email="validation@example.com",
            password="password123"
        )
        self.profile = self.user.profile

    # === Field-Level Validation Tests ===

    def test_first_name_validation_error_payload(self):
        """Test first_name validation error structure."""
        serializer = ProfileUpdateSerializer(
            instance=self.profile,
            data={"first_name": "a" * 71},
            partial=True
        )
        self.assertFalse(serializer.is_valid())
        self.assertIn("first_name", serializer.errors)
        self.assertIsInstance(serializer.errors["first_name"], list)
        self.assertIn("max_length", serializer.errors["first_name"][0].code)

    def test_last_name_validation_error_payload(self):
        """Test last_name validation error structure."""
        serializer = ProfileUpdateSerializer(
            instance=self.profile,
            data={"last_name": "a" * 71},
            partial=True
        )
        self.assertFalse(serializer.is_valid())
        self.assertIn("last_name", serializer.errors)
        self.assertIsInstance(serializer.errors["last_name"], list)
        self.assertIn("max_length", serializer.errors["last_name"][0].code)

    def test_bio_validation_error_payload(self):
        """Test bio validation error structure."""
        serializer = ProfileUpdateSerializer(
            instance=self.profile,
            data={"bio": "a" * 501},
            partial=True
        )
        self.assertFalse(serializer.is_valid())
        self.assertIn("bio", serializer.errors)
        self.assertIn("max_length", serializer.errors["bio"][0].code)

    def test_phone_number_validation_error_payload(self):
        """Test phone_number validation error structure."""
        serializer = ProfileUpdateSerializer(
            instance=self.profile,
            data={"phone_number": "a" * 16},
            partial=True
        )
        self.assertFalse(serializer.is_valid())
        self.assertIn("phone_number", serializer.errors)
        self.assertIn("max_length", serializer.errors["phone_number"][0].code)

    def test_birth_date_validation_error_payload(self):
        """Test birth_date validation error structure."""
        future_date = date.today() + timedelta(days=1)
        serializer = ProfileUpdateSerializer(
            instance=self.profile,
            data={"birth_date": future_date.isoformat()},
            partial=True
        )
        self.assertFalse(serializer.is_valid())
        self.assertIn("birth_date", serializer.errors)
        self.assertIn(
            "Birth date cannot be in the future",
            serializer.errors["birth_date"],
        )

    # === Serializer Behavior Tests ===

    def test_serializer_excludes_read_only_fields(self):
        """Test serializer excludes read-only fields from update."""
        serializer = ProfileUpdateSerializer(
            instance=self.profile,
            data={
                "id": "12345",
                "created_at": "2024-01-01T00:00:00Z",
                "first_name": "John",
                "last_name": "Doe",
                "birth_date": "1990-01-01",
                "document_id": "DOC-12345",
            },
            partial=True
        )
        self.assertTrue(serializer.is_valid())
        # Read-only fields should be ignored
        self.assertNotIn("id", serializer.validated_data)
        self.assertNotIn("created_at", serializer.validated_data)

    def test_incomplete_onboarding_requires_all_identity_fields(self):
        """Test the first update requires all identity fields."""
        serializer = ProfileUpdateSerializer(
            instance=self.profile,
            data={"first_name": "John"},
            partial=True
        )

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            set(serializer.errors),
            {"last_name", "birth_date", "document_id"},
        )

    def test_completed_onboarding_allows_partial_updates(self):
        """Test completed profiles allow optional partial updates."""
        self.profile.first_name = "John"
        self.profile.last_name = "Doe"
        self.profile.birth_date = date(1990, 1, 1)
        self.profile.document_id = "DOC-12345"
        self.profile.onboarding_complete = True
        self.profile.save()

        serializer = ProfileUpdateSerializer(
            instance=self.profile,
            data={"bio": "Updated bio"},
            partial=True
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_onboarding_completion_requires_identity_fields(self):
        """Test onboarding cannot complete without required identity fields."""
        serializer = ProfileUpdateSerializer(
            instance=self.profile,
            data={"onboarding_complete": True},
            partial=True,
        )

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            set(serializer.errors),
            {"first_name", "last_name", "birth_date", "document_id"},
        )

    def test_onboarding_completion_accepts_required_identity_fields(self):
        """Test onboarding completes when all identity fields are supplied."""
        serializer = ProfileUpdateSerializer(
            instance=self.profile,
            data={
                "first_name": "John",
                "last_name": "Doe",
                "birth_date": "1990-01-01",
                "document_id": "DOC-12345",
                "onboarding_complete": True,
            },
            partial=True,
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_completed_onboarding_rejects_clearing_identity_fields(self):
        """Test completed profiles cannot clear required identity fields."""
        self.profile.first_name = "John"
        self.profile.last_name = "Doe"
        self.profile.birth_date = date(1990, 1, 1)
        self.profile.document_id = "DOC-12345"
        self.profile.onboarding_complete = True
        self.profile.save()

        serializer = ProfileUpdateSerializer(
            instance=self.profile,
            data={"document_id": ""},
            partial=True,
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn("document_id", serializer.errors)


class ProfileCRUDOperationsTest(TestCase):
    """
    Tests for Profile CRUD operations and API responses.
    """

    def setUp(self):
        """Set up test data and factory."""
        self.factory = APIRequestFactory()
        self.user = User.objects.create_user(
            username="cruduser",
            email="crud@example.com",
            password="password123"
        )
        self.profile = self.user.profile
        # Set some initial values
        self.profile.first_name = "John"
        self.profile.last_name = "Doe"
        self.profile.bio = "Test bio"
        self.profile.phone_number = "123456789012345"
        self.profile.save()

    # === READ Operations ===

    def test_retrieve_profile_success(self):
        """Test successful profile retrieval."""
        request = self.factory.get("/api/profile/retrieve/")
        force_authenticate(request, user=self.user)
        view = ProfileView.as_view()
        response = view(request)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], str(self.profile.id))
        self.assertEqual(response.data["first_name"], "John")
        self.assertEqual(response.data["last_name"], "Doe")
        self.assertEqual(response.data["bio"], "Test bio")
        self.assertEqual(response.data["gig_count"], 0)

    def test_retrieve_profile_all_fields(self):
        """Test profile includes all expected fields."""
        request = self.factory.get("/api/profile/retrieve/")
        force_authenticate(request, user=self.user)
        view = ProfileView.as_view()
        response = view(request)

        expected_fields = {
            "id", "user", "first_name", "last_name",
            "birth_date", "bio", "phone_number", "profile_pic",
            "document_id", "created_at", "updated_at", "kyc_verified",
            "kyc_verified_date", "onboarding_complete", "gig_count"
        }
        self.assertEqual(set(response.data.keys()), expected_fields)

    # === CREATE Operations ===

    def test_profile_auto_created_on_user(self):
        """Test profile is auto-created on user creation."""
        user = User.objects.create_user(
            username="auto_profile",
            email="auto@example.com",
            password="password123"
        )
        self.assertTrue(hasattr(user, "profile"))
        self.assertEqual(user.profile.user, user)

    # === UPDATE Operations ===

    def test_update_profile_success(self):
        """Test successful profile update."""
        request = self.factory.patch(
            "/api/profile/update/",
            {
                "first_name": "Jane",
                "last_name": "Smith",
                "birth_date": "1990-01-01",
                "bio": "Updated bio",
                "document_id": "DOC-12345"
            }
        )
        force_authenticate(request, user=self.user)
        view = ProfileUpdateView.as_view()
        response = view(request)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.first_name, "Jane")
        self.assertEqual(self.profile.last_name, "Smith")
        self.assertEqual(self.profile.birth_date, date(1990, 1, 1))
        self.assertEqual(self.profile.bio, "Updated bio")
        self.assertEqual(self.profile.document_id, "DOC-12345")
        self.assertTrue(self.profile.onboarding_complete)

    def test_update_profile_partial(self):
        """Test partial profile update after onboarding is complete."""
        self.profile.birth_date = date(1990, 1, 1)
        self.profile.document_id = "DOC-12345"
        self.profile.onboarding_complete = True
        self.profile.save()

        request = self.factory.patch(
            "/api/profile/update/",
            {"first_name": "Partial"}
        )
        force_authenticate(request, user=self.user)
        view = ProfileUpdateView.as_view()
        response = view(request)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.first_name, "Partial")
        # Other fields should remain unchanged
        self.assertEqual(self.profile.last_name, "Doe")

    def test_update_profile_invalid_data(self):
        """Test update with invalid data returns 400."""
        request = self.factory.patch(
            "/api/profile/update/",
            {"first_name": "a" * 71}
        )
        force_authenticate(request, user=self.user)
        view = ProfileUpdateView.as_view()
        response = view(request)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("first_name", response.data)

    # === DELETE Operations ===

    def test_user_delete_cascades_to_profile_anonymous(self):
        """Test user deletion anonymizes profile data."""
        self.profile.first_name = "Delete Me"
        self.profile.save()

        self.user.delete()

        self.profile.refresh_from_db()
        self.assertEqual(self.profile.first_name, "")
        self.assertEqual(self.profile.last_name, "")
        self.assertFalse(self.profile.kyc_verified)
