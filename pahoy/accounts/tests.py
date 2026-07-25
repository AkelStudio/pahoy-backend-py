from django.test import TestCase
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from rest_framework.test import APIClient
from rest_framework import status

from .models import User
from .serializers import RegisterSerializer, LoginSerializer, TokenObtainSerializer


class RegisterSerializerTest(TestCase):
    """
    Tests for RegisterSerializer validation.
    
    Tests both unit-level validation (field-level and serializer-level)
    and integration with the database for uniqueness checks.
    
    Validates Property 3: Registration Rejects Invalid Data
    Validates Requirements 4.2, 4.3, 4.5
    """

    def setUp(self):
        """Set up test data for serializer tests."""
        self.valid_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "SecurePass123",
            "password_confirm": "SecurePass123",
        }

    def test_password_mismatch_validation(self):
        """
        Test that password confirmation mismatch raises validation error.
        
        Validates: Requirements 4.2, 4.5
        """
        invalid_data = self.valid_data.copy()
        invalid_data["password_confirm"] = "DifferentPassword123"
        
        serializer = RegisterSerializer(data=invalid_data)
        
        with self.assertRaises(ValidationError) as context:
            serializer.is_valid(raise_exception=True)
        
        self.assertIn("password_confirm", context.exception.detail)
        error_detail = context.exception.detail["password_confirm"]
        # Error detail can be a list or string depending on validation type
        error_msg = str(error_detail[0]) if isinstance(error_detail, list) else str(error_detail)
        self.assertEqual(error_msg, "Passwords do not match")

    def test_duplicate_username_validation(self):
        """
        Test that duplicate username raises validation error.
        
        Validates: Requirements 4.2, 4.3
        """
        # Create existing user
        User.objects.create_user(
            username="existinguser",
            email="existing@example.com",
            password="TestPass123!"
        )
        
        invalid_data = self.valid_data.copy()
        invalid_data["username"] = "existinguser"
        
        serializer = RegisterSerializer(data=invalid_data)
        
        with self.assertRaises(ValidationError) as context:
            serializer.is_valid(raise_exception=True)
        
        self.assertIn("username", context.exception.detail)
        error_detail = context.exception.detail["username"]
        error_msg = str(error_detail[0]) if isinstance(error_detail, list) else str(error_detail)
        self.assertEqual(error_msg, "Username is already in use")

    def test_duplicate_email_validation(self):
        """
        Test that duplicate email raises validation error.
        
        Validates: Requirements 4.2, 4.3
        """
        # Create existing user
        User.objects.create_user(
            username="existinguser",
            email="existing@example.com",
            password="TestPass123!"
        )
        
        invalid_data = self.valid_data.copy()
        invalid_data["email"] = "existing@example.com"
        
        serializer = RegisterSerializer(data=invalid_data)
        
        with self.assertRaises(ValidationError) as context:
            serializer.is_valid(raise_exception=True)
        
        self.assertIn("email", context.exception.detail)
        error_detail = context.exception.detail["email"]
        error_msg = str(error_detail[0]) if isinstance(error_detail, list) else str(error_detail)
        self.assertEqual(error_msg, "Email is already in use")

    def test_duplicate_email_case_insensitive(self):
        """
        Test that duplicate email validation is case-insensitive.
        
        Validates: Requirements 4.2, 4.3
        """
        # Create existing user with lowercase email
        User.objects.create_user(
            username="existinguser",
            email="existing@example.com",
            password="TestPass123!"
        )
        
        invalid_data = self.valid_data.copy()
        invalid_data["email"] = "EXISTING@EXAMPLE.COM"  # Uppercase
        
        serializer = RegisterSerializer(data=invalid_data)
        
        # Validate at serializer level first (before save)
        is_valid = serializer.is_valid()
        self.assertFalse(is_valid)
        self.assertIn("email", serializer.errors)
        
        # The serializer's validate_email method should catch this
        # But if it doesn't, the model's unique constraint will raise on save
        error_detail = serializer.errors["email"]
        error_msg = str(error_detail[0]) if isinstance(error_detail, list) else str(error_detail)
        # Check for either the serializer message or model constraint message
        self.assertTrue(
            error_msg == "Email is already in use" or 
            error_msg == "Email is already in use"
        )

    def test_duplicate_username_case_insensitive(self):
        """
        Test that duplicate username validation is case-insensitive.
        
        Validates: Requirements 4.2, 4.3
        """
        # Create existing user with lowercase username
        User.objects.create_user(
            username="existinguser",
            email="existing@example.com",
            password="TestPass123!"
        )
        
        invalid_data = self.valid_data.copy()
        invalid_data["username"] = "EXISTINGUSER"  # Uppercase
        
        serializer = RegisterSerializer(data=invalid_data)
        
        # Validate at serializer level first (before save)
        is_valid = serializer.is_valid()
        self.assertFalse(is_valid)
        self.assertIn("username", serializer.errors)
        
        # The serializer's validate_username method should catch this
        error_detail = serializer.errors["username"]
        error_msg = str(error_detail[0]) if isinstance(error_detail, list) else str(error_detail)
        # Check for either the serializer message or model constraint message
        self.assertTrue(
            error_msg == "Username is already in use" or 
            error_msg == "Username is already in use"
        )

    def test_missing_username_validation(self):
        """
        Test that missing username raises validation error.
        
        Validates: Requirements 4.2, 4.5
        """
        invalid_data = self.valid_data.copy()
        del invalid_data["username"]
        
        serializer = RegisterSerializer(data=invalid_data)
        
        with self.assertRaises(ValidationError) as context:
            serializer.is_valid(raise_exception=True)
        
        self.assertIn("username", context.exception.detail)

    def test_empty_username_validation(self):
        """
        Test that empty username raises validation error.
        
        Validates: Requirements 4.2, 4.5
        """
        invalid_data = self.valid_data.copy()
        invalid_data["username"] = ""
        
        serializer = RegisterSerializer(data=invalid_data)
        
        with self.assertRaises(ValidationError) as context:
            serializer.is_valid(raise_exception=True)
        
        self.assertIn("username", context.exception.detail)

    def test_missing_email_validation(self):
        """
        Test that missing email raises validation error.
        
        Validates: Requirements 4.2, 4.5
        """
        invalid_data = self.valid_data.copy()
        del invalid_data["email"]
        
        serializer = RegisterSerializer(data=invalid_data)
        
        with self.assertRaises(ValidationError) as context:
            serializer.is_valid(raise_exception=True)
        
        self.assertIn("email", context.exception.detail)

    def test_empty_email_validation(self):
        """
        Test that empty email raises validation error.
        
        Validates: Requirements 4.2, 4.5
        """
        invalid_data = self.valid_data.copy()
        invalid_data["email"] = ""
        
        serializer = RegisterSerializer(data=invalid_data)
        
        with self.assertRaises(ValidationError) as context:
            serializer.is_valid(raise_exception=True)
        
        self.assertIn("email", context.exception.detail)

    def test_invalid_email_format_validation(self):
        """
        Test that invalid email format raises validation error.
        
        Validates: Requirements 4.2, 4.5
        """
        invalid_data = self.valid_data.copy()
        invalid_data["email"] = "not-an-email"
        
        serializer = RegisterSerializer(data=invalid_data)
        
        with self.assertRaises(ValidationError) as context:
            serializer.is_valid(raise_exception=True)
        
        self.assertIn("email", context.exception.detail)

    def test_password_too_short_validation(self):
        """
        Test that password less than 8 characters raises validation error.
        
        Validates: Requirements 4.2, 4.5
        """
        invalid_data = self.valid_data.copy()
        invalid_data["password"] = "Short1!"
        invalid_data["password_confirm"] = "Short1!"
        
        serializer = RegisterSerializer(data=invalid_data)
        
        with self.assertRaises(ValidationError) as context:
            serializer.is_valid(raise_exception=True)
        
        self.assertIn("password", context.exception.detail)

    def test_password_exactly_8_characters_valid(self):
        """
        Test that password exactly 8 characters is valid.
        
        Validates: Requirements 4.2, 4.5
        """
        valid_data = self.valid_data.copy()
        valid_data["password"] = "MinPass1"
        valid_data["password_confirm"] = "MinPass1"
        
        serializer = RegisterSerializer(data=valid_data)
        
        # Should not raise validation error
        self.assertTrue(serializer.is_valid())

    def test_successful_registration(self):
        """
        Test that valid registration data creates user successfully.
        
        Validates: Requirements 4.1, 4.4
        """
        serializer = RegisterSerializer(data=self.valid_data)
        
        self.assertTrue(serializer.is_valid())
        user = serializer.save()
        
        self.assertEqual(user.username, self.valid_data["username"])
        self.assertEqual(user.email, self.valid_data["email"])
        self.assertTrue(user.check_password(self.valid_data["password"]))


class RegisterViewTest(TestCase):

    def setUp(self):
        """Set up test client for view tests."""
        self.client = APIClient()
        self.valid_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "SecurePass123",
            "password_confirm": "SecurePass123",
        }

    def test_registration_creates_user_record(self):
        """
        Test that valid registration data creates a user record in the database.
        
        Validates: Requirements 4.1, 4.4
        """
        user_count_before = User.objects.count()
        
        response = self.client.post("/api/auth/register/", self.valid_data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        user_count_after = User.objects.count()
        self.assertEqual(user_count_after, user_count_before + 1)
        
        user = User.objects.get(username=self.valid_data["username"])
        
        self.assertEqual(user.username, self.valid_data["username"])
        self.assertEqual(user.email, self.valid_data["email"])
        self.assertTrue(user.check_password(self.valid_data["password"]))

    def test_registration_password_hashed(self):
        """
        Test that password is properly hashed and not stored in plain text.
        
        Validates: Requirements 4.1, 4.4
        """
        self.client.post("/api/auth/register/", self.valid_data, format="json")
        user = User.objects.get(username=self.valid_data["username"])
        
        self.assertTrue(user.check_password(self.valid_data["password"]))
        self.assertNotEqual(user.password, self.valid_data["password"])

    def test_registration_returns_201_created(self):
        """
        Test that successful registration returns 201 Created status.
        
        Validates: Requirements 4.1, 4.4
        """
        response = self.client.post("/api/auth/register/", self.valid_data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_registration_response_includes_user_data(self):
        """
        Test that registration response includes expected user data fields.
        
        Validates: Requirements 4.1, 4.4
        """
        response = self.client.post("/api/auth/register/", self.valid_data, format="json")
        
        response_data = response.json()
        user_data = response_data["user"]
        self.assertIn("id", user_data)
        self.assertIn("username", user_data)
        self.assertIn("email", user_data)
        self.assertIn("is_staff", user_data)
        self.assertIn("is_active", user_data)
        self.assertIn("created_at", user_data)
        self.assertIn("token", response_data)
        self.assertTrue(response_data["token"])

    def test_registration_response_excludes_password(self):
        """
        Test that registration response does NOT include password field.
        
        Validates: Requirements 4.1, 4.4
        """
        response = self.client.post("/api/auth/register/", self.valid_data, format="json")
        
        response_data = response.json()
        self.assertNotIn("password", response_data)

    def test_registration_with_property_based_inputs(self):
        """
        Property test: Verify registration works with multiple valid username/email combinations.
        
        Validates: Requirements 4.1, 4.4
        """
        test_cases = [
            {"username": "user1", "email": "user1@example.com"},
            {"username": "user2", "email": "user2@test.org"},
            {"username": "user3", "email": "user3@domain.net"},
            {"username": "test_user_4", "email": "test4@example.com"},
            {"username": "user5test", "email": "user5@test.org"},
        ]
        
        for i, case in enumerate(test_cases):
            registration_data = {
                "username": case["username"],
                "email": case["email"],
                "password": f"SecurePass{i}!",
                "password_confirm": f"SecurePass{i}!",
            }
            
            user_count_before = User.objects.count()
            
            response = self.client.post("/api/auth/register/", registration_data, format="json")
            
            self.assertEqual(
                response.status_code, 
                status.HTTP_201_CREATED,
                f"Failed for username={case['username']}, email={case['email']}"
            )
            
            user_count_after = User.objects.count()
            self.assertEqual(user_count_after, user_count_before + 1)
            
            user = User.objects.get(username=case["username"])
            self.assertEqual(user.username, case["username"])
            self.assertEqual(user.email, case["email"])


class LoginSerializerTest(TestCase):

    def setUp(self):
        """Set up test data for serializer tests."""
        self.valid_password = "SecurePass123"
        self.valid_user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password=self.valid_password
        )

    def test_invalid_email(self):
        """
        Test that invalid email raises validation error.
        
        Validates: Requirements 5.2, 8.5
        """
        invalid_data = {
            "email": "wrong@example.com",
            "password": self.valid_password
        }
        
        serializer = LoginSerializer(data=invalid_data)
        
        with self.assertRaises(serializers.ValidationError) as context:
            serializer.is_valid(raise_exception=True)
        
        self.assertIn("non_field_errors", context.exception.detail)
        error_detail = context.exception.detail["non_field_errors"]
        error_msg = str(error_detail[0]) if isinstance(error_detail, list) else str(error_detail)
        self.assertEqual(error_msg, "Invalid credentials")

    def test_invalid_password(self):
        """
        Test that invalid password raises validation error.
        
        Validates: Requirements 5.2, 8.5
        """
        invalid_data = {
            "email": self.valid_user.email,
            "password": "WrongPassword123"
        }
        
        serializer = LoginSerializer(data=invalid_data)
        
        with self.assertRaises(serializers.ValidationError) as context:
            serializer.is_valid(raise_exception=True)
        
        self.assertIn("non_field_errors", context.exception.detail)
        error_detail = context.exception.detail["non_field_errors"]
        error_msg = str(error_detail[0]) if isinstance(error_detail, list) else str(error_detail)
        self.assertEqual(error_msg, "Invalid credentials")

    def test_non_existent_user(self):
        """
        Test that non-existent user raises validation error.
        
        Validates: Requirements 5.2, 8.5
        """
        invalid_data = {
            "email": "nonexistent@example.com",
            "password": "SomePassword123"
        }
        
        serializer = LoginSerializer(data=invalid_data)
        
        with self.assertRaises(serializers.ValidationError) as context:
            serializer.is_valid(raise_exception=True)
        
        self.assertIn("non_field_errors", context.exception.detail)
        error_detail = context.exception.detail["non_field_errors"]
        error_msg = str(error_detail[0]) if isinstance(error_detail, list) else str(error_detail)
        self.assertEqual(error_msg, "Invalid credentials")

    def test_inactive_account(self):
        """
        Test that inactive account raises validation error.
        
        Validates: Requirements 5.2, 8.5
        """
        inactive_user = User.objects.create_user(
            username="inactiveuser",
            email="inactive@example.com",
            password=self.valid_password
        )
        inactive_user.is_active = False
        inactive_user.save()
        
        inactive_data = {
            "email": inactive_user.email,
            "password": self.valid_password
        }
        
        serializer = LoginSerializer(data=inactive_data)
        
        with self.assertRaises(serializers.ValidationError) as context:
            serializer.is_valid(raise_exception=True)
        
        self.assertIn("non_field_errors", context.exception.detail)
        error_detail = context.exception.detail["non_field_errors"]
        error_msg = str(error_detail[0]) if isinstance(error_detail, list) else str(error_detail)
        self.assertEqual(error_msg, "Invalid credentials")

    def test_empty_email(self):
        """
        Test that empty email raises validation error.
        
        Validates: Requirements 5.2, 8.5
        """
        invalid_data = {
            "email": "",
            "password": self.valid_password
        }
        
        serializer = LoginSerializer(data=invalid_data)
        
        with self.assertRaises(serializers.ValidationError) as context:
            serializer.is_valid(raise_exception=True)
        
        self.assertIn("email", context.exception.detail)

    def test_empty_password(self):
        """
        Test that empty password raises validation error.
        
        Validates: Requirements 5.2, 8.5
        """
        invalid_data = {
            "email": self.valid_user.email,
            "password": ""
        }
        
        serializer = LoginSerializer(data=invalid_data)
        
        with self.assertRaises(serializers.ValidationError) as context:
            serializer.is_valid(raise_exception=True)
        
        self.assertIn("password", context.exception.detail)

    def test_missing_email(self):
        """
        Test that missing email raises validation error.
        
        Validates: Requirements 5.2, 8.5
        """
        invalid_data = {
            "password": self.valid_password
        }
        
        serializer = LoginSerializer(data=invalid_data)
        
        with self.assertRaises(serializers.ValidationError) as context:
            serializer.is_valid(raise_exception=True)
        
        self.assertIn("email", context.exception.detail)

    def test_missing_password(self):
        """
        Test that missing password raises validation error.
        
        Validates: Requirements 5.2, 8.5
        """
        invalid_data = {
            "email": self.valid_user.email
        }
        
        serializer = LoginSerializer(data=invalid_data)
        
        with self.assertRaises(serializers.ValidationError) as context:
            serializer.is_valid(raise_exception=True)
        
        self.assertIn("password", context.exception.detail)

    def test_successful_login(self):
        """
        Test that valid credentials return validated data with user object.
        
        Validates: Requirements 5.1, 5.4
        """
        valid_data = {
            "email": self.valid_user.email,
            "password": self.valid_password
        }
        
        serializer = LoginSerializer(data=valid_data)
        
        self.assertTrue(serializer.is_valid())
        validated_data = serializer.validated_data
        
        self.assertEqual(validated_data["user"], self.valid_user)
        self.assertEqual(validated_data["user"].username, self.valid_user.username)


class LoginViewTest(TestCase):

    def setUp(self):
        """Set up test client and test data for view tests."""
        from django.test import Client
        self.client = Client(enforce_csrf_checks=False)
        self.valid_password = "SecurePass123"
        self.valid_user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password=self.valid_password
        )

    def test_successful_login_creates_session(self):
        """
        Test that valid login creates a session in the database.
        
        Validates: Requirements 5.1, 5.4
        """
        from django.contrib.sessions.models import Session
        session_count_before = Session.objects.count()
        
        login_data = {
            "email": self.valid_user.email,
            "password": self.valid_password
        }
        response = self.client.post("/api/auth/login/", login_data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        session_count_after = Session.objects.count()
        self.assertEqual(session_count_after, session_count_before + 1)

    def test_successful_login_sets_session_cookie(self):
        """
        Test that successful login sets a session cookie in the response.
        
        Validates: Requirements 5.1, 5.4, 5.5
        """
        login_data = {
            "email": self.valid_user.email,
            "password": self.valid_password
        }
        response = self.client.post("/api/auth/login/", login_data, format="json")
        
        self.assertIn("sessionid", response.cookies)
        
        session_cookie = response.cookies["sessionid"]
        self.assertTrue(len(session_cookie.value) > 0)

    def test_successful_login_returns_user_data(self):
        """
        Test that successful login returns user profile data in response.
        
        Validates: Requirements 5.1, 5.4
        """
        login_data = {
            "email": self.valid_user.email,
            "password": self.valid_password
        }
        response = self.client.post("/api/auth/login/", login_data, format="json")
        
        response_data = response.json()
        user_data = response_data["user"]
        self.assertEqual(user_data["id"], str(self.valid_user.id))
        self.assertEqual(user_data["username"], self.valid_user.username)
        self.assertEqual(user_data["email"], self.valid_user.email)
        self.assertEqual(user_data["is_staff"], self.valid_user.is_staff)
        self.assertEqual(user_data["is_active"], self.valid_user.is_active)
        self.assertIn("created_at", user_data)
        self.assertIn("token", response_data)

    def test_successful_login_returns_200_ok(self):
        """
        Test that successful login returns 200 OK status.
        
        Validates: Requirements 5.1, 5.4
        """
        login_data = {
            "email": self.valid_user.email,
            "password": self.valid_password
        }
        response = self.client.post("/api/auth/login/", login_data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_login_persists_across_requests(self):
        """
        Test that session persists across multiple requests using the session cookie.
        
        Validates: Requirements 5.5, 9.1
        """
        login_data = {
            "email": self.valid_user.email,
            "password": self.valid_password
        }
        response = self.client.post("/api/auth/login/", login_data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        response = self.client.get("/api/auth/user/")
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        self.assertEqual(response_data["username"], self.valid_user.username)

    def test_login_with_property_based_credentials(self):
        """
        Property test: Verify login works with multiple valid user credentials.
        
        Validates: Requirements 5.1, 5.4
        """
        test_users = [
            {"username": "user1", "email": "user1@example.com", "password": "TestPass1!"},
            {"username": "user2", "email": "user2@test.org", "password": "TestPass2!"},
            {"username": "user3", "email": "user3@domain.net", "password": "TestPass3!"},
        ]
        
        for i, user_data in enumerate(test_users):
            user = User.objects.create_user(
                username=user_data["username"],
                email=user_data["email"],
                password=user_data["password"]
            )
            
            login_data = {
                "email": user_data["email"],
                "password": user_data["password"]
            }
            
            response = self.client.post("/api/auth/login/", login_data, format="json")
            
            self.assertEqual(
                response.status_code, 
                status.HTTP_200_OK,
                f"Failed for email={user_data['email']}"
            )
            
            self.assertTrue(
                User.objects.filter(username=user_data["username"]).exists()
            )


class RegistrationErrorTest(TestCase):

    """
    Tests for registration error responses.
    
    Tests invalid registration scenarios to verify:
    - 400 Bad Request status codes
    - Generic error messages (no user enumeration)
    - Validation of all required fields
    
    Validates Requirements 4.2, 11.1
    """

    def setUp(self):
        """Set up test client for error response tests."""
        self.client = APIClient()
        self.base_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "SecurePass123",
            "password_confirm": "SecurePass123",
        }

    def test_missing_username_returns_400(self):
        """Test that missing username returns 400 Bad Request."""
        data = self.base_data.copy()
        del data["username"]
        
        response = self.client.post("/api/auth/register/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        self.assertIn("username", response_data)

    def test_missing_email_returns_400(self):
        """Test that missing email returns 400 Bad Request."""
        data = self.base_data.copy()
        del data["email"]
        
        response = self.client.post("/api/auth/register/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        self.assertIn("email", response_data)

    def test_missing_password_returns_400(self):
        """Test that missing password returns 400 Bad Request."""
        data = self.base_data.copy()
        del data["password"]
        
        response = self.client.post("/api/auth/register/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        self.assertIn("password", response_data)

    def test_missing_password_confirm_returns_400(self):
        """Test that missing password confirmation returns 400 Bad Request."""
        data = self.base_data.copy()
        del data["password_confirm"]
        
        response = self.client.post("/api/auth/register/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        self.assertIn("password_confirm", response_data)

    def test_password_too_short_returns_400(self):
        """Test that password less than 8 characters returns 400 Bad Request."""
        data = self.base_data.copy()
        data["password"] = "Short1!"
        data["password_confirm"] = "Short1!"
        
        response = self.client.post("/api/auth/register/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        self.assertIn("password", response_data)

    def test_password_mismatch_returns_400(self):
        """Test that password confirmation mismatch returns 400 Bad Request."""
        data = self.base_data.copy()
        data["password_confirm"] = "DifferentPassword123"
        
        response = self.client.post("/api/auth/register/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        self.assertIn("password_confirm", response_data)

    def test_invalid_email_format_returns_400(self):
        """Test that invalid email format returns 400 Bad Request."""
        data = self.base_data.copy()
        data["email"] = "not-an-email"
        
        response = self.client.post("/api/auth/register/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        self.assertIn("email", response_data)

    def test_duplicate_username_returns_400(self):
        """Test that duplicate username returns 400 Bad Request."""
        User.objects.create_user(
            username="existinguser",
            email="existing@example.com",
            password="TestPass123!"
        )
        
        data = self.base_data.copy()
        data["username"] = "existinguser"
        
        response = self.client.post("/api/auth/register/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        self.assertIn("username", response_data)

    def test_duplicate_email_returns_400(self):
        """Test that duplicate email returns 400 Bad Request."""
        User.objects.create_user(
            username="existinguser",
            email="existing@example.com",
            password="TestPass123!"
        )
        
        data = self.base_data.copy()
        data["email"] = "existing@example.com"
        
        response = self.client.post("/api/auth/register/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        self.assertIn("email", response_data)

    def test_empty_username_returns_400(self):
        """Test that empty username returns 400 Bad Request."""
        data = self.base_data.copy()
        data["username"] = ""
        
        response = self.client.post("/api/auth/register/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        self.assertIn("username", response_data)

    def test_empty_email_returns_400(self):
        """Test that empty email returns 400 Bad Request."""
        data = self.base_data.copy()
        data["email"] = ""
        
        response = self.client.post("/api/auth/register/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        self.assertIn("email", response_data)

    def test_empty_password_returns_400(self):
        """Test that empty password returns 400 Bad Request."""
        data = self.base_data.copy()
        data["password"] = ""
        
        response = self.client.post("/api/auth/register/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        self.assertIn("password", response_data)

    def test_case_insensitive_username_duplicate(self):
        """Test that case-insensitive username duplicate returns 400 Bad Request."""
        User.objects.create_user(
            username="existinguser",
            email="existing@example.com",
            password="TestPass123!"
        )
        
        data = self.base_data.copy()
        data["username"] = "EXISTINGUSER"
        
        response = self.client.post("/api/auth/register/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        self.assertIn("username", response_data)

    def test_case_insensitive_email_duplicate(self):
        """Test that case-insensitive email duplicate returns 400 Bad Request."""
        User.objects.create_user(
            username="existinguser",
            email="existing@example.com",
            password="TestPass123!"
        )
        
        data = self.base_data.copy()
        data["email"] = "EXISTING@EXAMPLE.COM"
        
        response = self.client.post("/api/auth/register/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        self.assertIn("email", response_data)


class LoginErrorTest(TestCase):

    """
    Tests for login error responses.
    
    Tests invalid login scenarios to verify:
    - 401 Unauthorized status codes
    - Generic error messages (no user enumeration)
    - Inactive account handling
    
    Validates Requirements 5.2, 11.1
    """

    def setUp(self):
        """Set up test client for error response tests."""
        self.client = APIClient()
        self.valid_password = "SecurePass123"
        self.valid_user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password=self.valid_password
        )

    def test_wrong_email_returns_401(self):
        """Test that wrong email returns 401 Unauthorized."""
        data = {
            "email": "wrong@example.com",
            "password": self.valid_password
        }
        
        response = self.client.post("/api/auth/login/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        response_data = response.json()
        self.assertIn("non_field_errors", response_data)
        error_msg = str(response_data["non_field_errors"])
        self.assertIn("Invalid credentials", error_msg)

    def test_wrong_password_returns_401(self):
        """Test that wrong password returns 401 Unauthorized."""
        data = {
            "email": self.valid_user.email,
            "password": "WrongPassword123"
        }
        
        response = self.client.post("/api/auth/login/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        response_data = response.json()
        self.assertIn("non_field_errors", response_data)

    def test_non_existent_user_returns_401(self):
        """Test that non-existent user returns 401 Unauthorized."""
        data = {
            "email": "nonexistent@example.com",
            "password": "SomePassword123"
        }
        
        response = self.client.post("/api/auth/login/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        response_data = response.json()
        self.assertIn("non_field_errors", response_data)

    def test_inactive_user_returns_401(self):
        """Test that inactive user returns 401 Unauthorized."""
        inactive_user = User.objects.create_user(
            username="inactiveuser",
            email="inactive@example.com",
            password=self.valid_password
        )
        inactive_user.is_active = False
        inactive_user.save()
        
        data = {
            "email": inactive_user.email,
            "password": self.valid_password
        }
        
        response = self.client.post("/api/auth/login/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        response_data = response.json()
        self.assertIn("non_field_errors", response_data)

    def test_empty_email_returns_401(self):
        """Test that empty email returns 401 Unauthorized."""
        data = {
            "email": "",
            "password": self.valid_password
        }
        
        response = self.client.post("/api/auth/login/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        response_data = response.json()
        self.assertIn("email", response_data)

    def test_empty_password_returns_401(self):
        """Test that empty password returns 401 Unauthorized."""
        data = {
            "email": self.valid_user.email,
            "password": ""
        }
        
        response = self.client.post("/api/auth/login/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        response_data = response.json()
        self.assertIn("password", response_data)

    def test_missing_email_returns_401(self):
        """Test that missing email returns 401 Unauthorized."""
        data = {
            "password": self.valid_password
        }
        
        response = self.client.post("/api/auth/login/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        response_data = response.json()
        self.assertIn("email", response_data)

    def test_missing_password_returns_401(self):
        """Test that missing password returns 401 Unauthorized."""
        data = {
            "email": self.valid_user.email
        }
        
        response = self.client.post("/api/auth/login/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        response_data = response.json()
        self.assertIn("password", response_data)

    def test_error_messages_are_generic_registration(self):
        """Test that registration error messages are generic."""
        User.objects.create_user(
            username="existentuser",
            email="existent@example.com",
            password="TestPass123!"
        )
        
        data = {
            "username": "existentuser",
            "email": "new@example.com",
            "password": "SecurePass123",
            "password_confirm": "SecurePass123",
        }
        
        response = self.client.post("/api/auth/register/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        
        username_error = str(response_data.get("username", ""))
        self.assertNotIn("exists", username_error.lower())

    def test_error_messages_are_generic_login(self):
        """Test that login error messages are generic."""
        data = {
            "email": "nonexistent12345@example.com",
            "password": "SomePassword123"
        }
        
        response = self.client.post("/api/auth/login/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        response_data = response.json()
        
        non_field_errors = str(response_data.get("non_field_errors", ""))
        self.assertTrue(
            "Invalid credentials" in non_field_errors or
            "invalid" in non_field_errors.lower()
        )
        self.assertNotIn("does not exist", non_field_errors.lower())

    def test_both_invalid_email_and_password_returns_generic_error(self):
        """Test that invalid email AND password return generic error."""
        data = {
            "email": "wrong@example.com",
            "password": "wrongpassword"
        }
        
        response = self.client.post("/api/auth/login/", data, format="json")
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        response_data = response.json()
        self.assertIn("non_field_errors", response_data)
        error_msg = str(response_data["non_field_errors"])
        self.assertIn("Invalid credentials", error_msg)


class TokenObtainViewTest(TestCase):
    """Tests for email-based token authentication."""

    def setUp(self):
        self.client = APIClient()
        self.password = "SecurePass123"
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password=self.password,
        )

    def test_serializer_requires_email(self):
        serializer = TokenObtainSerializer(
            data={"username": self.user.email, "password": self.password}
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn("email", serializer.errors)

    def test_successful_token_obtain_uses_email(self):
        response = self.client.post(
            "/api/auth/token/obtain/",
            {"email": self.user.email, "password": self.password},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        self.assertIn("token", response_data)
        self.assertEqual(response_data["user"]["email"], self.user.email)
        self.assertNotIn("password", response_data)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {response_data['token']}"
        )
        protected_response = self.client.get("/api/auth/user/")
        self.assertEqual(protected_response.status_code, status.HTTP_200_OK)
        self.assertEqual(protected_response.json()["id"], str(self.user.id))

    def test_username_request_is_rejected(self):
        response = self.client.post(
            "/api/auth/token/obtain/",
            {"username": self.user.email, "password": self.password},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", response.json())

    def test_missing_email_returns_400(self):
        response = self.client.post(
            "/api/auth/token/obtain/",
            {"password": self.password},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", response.json())

    def test_invalid_email_format_returns_400(self):
        response = self.client.post(
            "/api/auth/token/obtain/",
            {"email": "not-an-email", "password": self.password},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", response.json())

    def test_missing_password_returns_400(self):
        response = self.client.post(
            "/api/auth/token/obtain/",
            {"email": self.user.email},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.json())

    def test_invalid_credentials_return_401(self):
        response = self.client.post(
            "/api/auth/token/obtain/",
            {"email": self.user.email, "password": "WrongPassword123"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(response.json(), {"detail": "Invalid credentials"})

    def test_inactive_user_returns_401(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])

        response = self.client.post(
            "/api/auth/token/obtain/",
            {"email": self.user.email, "password": self.password},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(response.json(), {"detail": "Invalid credentials"})


class CaseInsensitiveEmailAuthenticationTest(TestCase):
    """Verify both public login endpoints accept mixed-case email input."""

    def setUp(self):
        self.client = APIClient()
        self.password = "SecurePass123"
        self.user = User.objects.create_user(
            username="caseuser",
            email="caseuser@example.com",
            password=self.password,
        )

    def test_session_login_accepts_mixed_case_email(self):
        response = self.client.post(
            "/api/auth/login/",
            {
                "email": "CASEUSER@EXAMPLE.COM",
                "password": self.password,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["user"]["id"], str(self.user.id))

    def test_token_obtain_accepts_mixed_case_email(self):
        response = self.client.post(
            "/api/auth/token/obtain/",
            {
                "email": "CASEUSER@EXAMPLE.COM",
                "password": self.password,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["user"]["id"], str(self.user.id))
