from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework import serializers
from accounts.serializers import LoginSerializer


User = get_user_model()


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
