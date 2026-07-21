from django.test import TestCase, override_settings
from django.contrib.auth import get_user_model
from accounts.serializers import LoginSerializer, RegisterSerializer, TokenRefreshSerializer
from accounts.views import TokenRefreshView


User = get_user_model()


@override_settings(
    SIMPLE_JWT={
        'ALGORITHM': 'HS256',
        'SIGNING_KEY': 'test-secret-key-for-unit-tests-only',
        'ISSUER': 'test-issuer',
    }
)
class LoginSerializerTest(TestCase):
    """Test cases for LoginSerializer"""

    def setUp(self):
        """Set up test data"""
        self.valid_credentials = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        self.user = User.objects.create_user(
            username=self.valid_credentials['username'],
            email='test@example.com',
            password=self.valid_credentials['password']
        )

    def test_valid_credentials(self):
        """Test serializer with valid credentials"""
        serializer = LoginSerializer(data=self.valid_credentials)
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.validated_data['user'], self.user)

    def test_missing_username(self):
        """Test serializer with missing username"""
        data = {'password': 'testpass123'}
        serializer = LoginSerializer(data=data)
        self.assertFalse(serializer.is_valid())

    def test_missing_password(self):
        """Test serializer with missing password"""
        data = {'username': 'testuser'}
        serializer = LoginSerializer(data=data)
        self.assertFalse(serializer.is_valid())

    def test_invalid_credentials(self):
        """Test serializer with invalid credentials"""
        data = {
            'username': 'testuser',
            'password': 'wrongpassword'
        }
        serializer = LoginSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)

    def test_inactive_user(self):
        """Test serializer with inactive user"""
        self.user.is_active = False
        self.user.save()

        data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        serializer = LoginSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)

    def test_user_not_found(self):
        """Test serializer with non-existent user"""
        data = {
            'username': 'nonexistentuser',
            'password': 'testpass123'
        }
        serializer = LoginSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)

    def test_username_max_length(self):
        """Test username field respects max_length"""
        long_username = 'a' * 151
        data = {
            'username': long_username,
            'password': 'testpass123'
        }
        serializer = LoginSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('username', serializer.errors)

    def test_password_write_only(self):
        """Test password field is write-only"""
        data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        serializer = LoginSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        # Password should be in validated_data (write_only affects serialization output)
        self.assertIn('password', serializer.validated_data)
        # But password should NOT be in the serialized output (.data)
        self.assertNotIn('password', serializer.data)


@override_settings(
    SIMPLE_JWT={
        'ALGORITHM': 'HS256',
        'SIGNING_KEY': 'test-secret-key-for-unit-tests-only',
        'ISSUER': 'test-issuer',
    }
)
class RegisterSerializerTest(TestCase):
    """Test cases for RegisterSerializer"""

    def setUp(self):
        """Set up test data"""
        self.valid_data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'Testpass123'
        }

    def test_valid_data(self):
        """Test serializer with valid registration data"""
        serializer = RegisterSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.validated_data['username'], 'newuser')
        self.assertEqual(serializer.validated_data['email'], 'newuser@example.com')
        self.assertEqual(serializer.validated_data['password'], 'Testpass123')

    def test_missing_username(self):
        """Test serializer with missing username"""
        data = {
            'email': 'newuser@example.com',
            'password': 'Testpass123'
        }
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('username', serializer.errors)

    def test_missing_email(self):
        """Test serializer with missing email"""
        data = {
            'username': 'newuser',
            'password': 'Testpass123'
        }
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('email', serializer.errors)

    def test_missing_password(self):
        """Test serializer with missing password"""
        data = {
            'username': 'newuser',
            'email': 'newuser@example.com'
        }
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('password', serializer.errors)

    def test_username_too_short(self):
        """Test serializer with username shorter than 3 characters"""
        data = {
            'username': 'ab',
            'email': 'newuser@example.com',
            'password': 'Testpass123'
        }
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('username', serializer.errors)

    def test_username_non_alphanumeric(self):
        """Test serializer with non-alphanumeric username"""
        data = {
            'username': 'new_user!@#',
            'email': 'newuser@example.com',
            'password': 'Testpass123'
        }
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('username', serializer.errors)

    def test_password_too_short(self):
        """Test serializer with password shorter than 8 characters"""
        data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'Test123'
        }
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('password', serializer.errors)

    def test_password_no_uppercase(self):
        """Test serializer with password missing uppercase letter"""
        data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'testpass123'
        }
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('password', serializer.errors)

    def test_password_no_lowercase(self):
        """Test serializer with password missing lowercase letter"""
        data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'TESTPASS123'
        }
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('password', serializer.errors)

    def test_password_no_digit(self):
        """Test serializer with password missing digit"""
        data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'Testpassword'
        }
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('password', serializer.errors)

    def test_email_normalization(self):
        """Test serializer normalizes email to lowercase"""
        data = {
            'username': 'newuser',
            'email': 'NewUser@Example.com',
            'password': 'Testpass123'
        }
        serializer = RegisterSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.validated_data['email'], 'newuser@example.com')

    def test_username_already_exists(self):
        """Test serializer rejects duplicate username"""
        # Create existing user
        User.objects.create_user(
            username='existinguser',
            email='existing@example.com',
            password='Testpass123'
        )

        data = {
            'username': 'existinguser',
            'email': 'newuser@example.com',
            'password': 'Testpass123'
        }
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('username', serializer.errors)

    def test_email_already_exists(self):
        """Test serializer rejects duplicate email"""
        # Create existing user
        User.objects.create_user(
            username='user1',
            email='duplicate@example.com',
            password='Testpass123'
        )

        data = {
            'username': 'newuser',
            'email': 'duplicate@example.com',
            'password': 'Testpass123'
        }
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('email', serializer.errors)

    def test_password_write_only(self):
        """Test password field is write-only"""
        data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'Testpass123'
        }
        serializer = RegisterSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        self.assertIn('password', serializer.validated_data)
        self.assertNotIn('password', serializer.data)


@override_settings(
    SIMPLE_JWT={
        'ALGORITHM': 'HS256',
        'SIGNING_KEY': 'test-secret-key-for-unit-tests-only',
        'ISSUER': 'test-issuer',
    }
)
class TokenRefreshSerializerTest(TestCase):
    """Test cases for TokenRefreshSerializer"""

    def setUp(self):
        """Set up test data"""
        from rest_framework_simplejwt.tokens import RefreshToken

        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='Testpass123'
        )
        self.refresh_token = str(RefreshToken.for_user(self.user))

    def test_valid_refresh_token(self):
        """Test serializer with valid refresh token"""
        data = {
            'refresh': self.refresh_token
        }
        serializer = TokenRefreshSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        self.assertIn('access', serializer.validated_data)
        self.assertIsInstance(serializer.validated_data['access'], str)

    def test_missing_token(self):
        """Test serializer with missing refresh token"""
        data = {}
        serializer = TokenRefreshSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('refresh', serializer.errors)

    def test_empty_token(self):
        """Test serializer with empty refresh token"""
        data = {
            'refresh': ''
        }
        serializer = TokenRefreshSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('refresh', serializer.errors)

    def test_invalid_token(self):
        """Test serializer with malformed refresh token"""
        data = {
            'refresh': 'invalid.token.string'
        }
        serializer = TokenRefreshSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)

    def test_expired_token(self):
        """Test serializer with expired refresh token"""
        from datetime import timedelta
        from rest_framework_simplejwt.tokens import RefreshToken

        # Create a token and manually expire it
        refresh = RefreshToken.for_user(self.user)
        refresh.set_exp(lifetime=timedelta(seconds=0))  # Expire immediately

        data = {
            'refresh': str(refresh)
        }
        serializer = TokenRefreshSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)

    def test_token_reuse(self):
        """Test serializer with previously used refresh token"""
        # Note: With simplejwt, tokens can be reused until they expire.
        # Token blacklisting would be needed to prevent reuse.
        # This test documents the current behavior.
        data = {
            'refresh': self.refresh_token
        }
        serializer = TokenRefreshSerializer(data=data)
        self.assertTrue(serializer.is_valid())


@override_settings(
    SIMPLE_JWT={
        'ALGORITHM': 'HS256',
        'SIGNING_KEY': 'test-secret-key-for-unit-tests-only',
        'ISSUER': 'test-issuer',
    }
)
class TokenRefreshViewTest(TestCase):
    """Test cases for TokenRefreshView"""

    def setUp(self):
        """Set up test data"""
        from rest_framework_simplejwt.tokens import RefreshToken

        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='Testpass123'
        )
        self.refresh_token = str(RefreshToken.for_user(self.user))

    def test_valid_refresh_token(self):
        """Test view with valid refresh token"""
        data = {
            'refresh': self.refresh_token
        }
        response = self.client.post(
            '/accounts/token/refresh/',
            data,
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn('access', response.json())
        self.assertIsInstance(response.json()['access'], str)

    def test_missing_refresh_token(self):
        """Test view with missing refresh token"""
        data = {}
        response = self.client.post(
            '/accounts/token/refresh/',
            data,
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)

    def test_empty_refresh_token(self):
        """Test view with empty refresh token"""
        data = {
            'refresh': ''
        }
        response = self.client.post(
            '/accounts/token/refresh/',
            data,
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)

    def test_invalid_refresh_token(self):
        """Test view with invalid refresh token"""
        data = {
            'refresh': 'invalid.token.string'
        }
        response = self.client.post(
            '/accounts/token/refresh/',
            data,
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)

    def test_expired_refresh_token(self):
        """Test view with expired refresh token"""
        from datetime import timedelta
        from rest_framework_simplejwt.tokens import RefreshToken

        refresh = RefreshToken.for_user(self.user)
        refresh.set_exp(lifetime=timedelta(seconds=0))

        data = {
            'refresh': str(refresh)
        }
        response = self.client.post(
            '/accounts/token/refresh/',
            data,
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
