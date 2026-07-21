from django.test import TestCase
from accounts.models import User
from hypothesis import given, settings, strategies as st
from hypothesis.extra.django import TestCase as HypothesisTestCase
import uuid


# Hypothesis strategy for generating usernames
username_strategy = st.text(
    min_size=1,
    max_size=150,
    alphabet=st.characters(blacklist_characters=' @\n\r\t\x00')
).filter(lambda x: len(x) > 0)


# Hypothesis strategy for generating emails
email_strategy = st.emails().map(lambda x: x.lower())


# Hypothesis strategy for generating UUIDs
uuid_strategy = st.uuids()


class UserManagerTestCase(HypothesisTestCase):
    """Test cases for UserManager class"""

    def setUp(self):
        """Set up test data"""
        self.username = 'testuser'
        self.email = 'test@example.com'
        self.password = 'testpass123'

    @given(username=username_strategy, email=email_strategy)
    @settings(deadline=None)
    def test_property_user_creation_preserves_cognito_sub(self, username, email):
        """
        Property 1: User creation preserves Cognito sub
        
        For any valid Cognito token payload with a 'sub' field,
        creating a user from the payload and then retrieving that user
        by their Cognito sub should return the same user record with
        matching attributes.
        
        Validates: Requirements 6.5
        """
        # Generate a random Cognito sub
        cognito_sub = str(uuid.uuid4())
        
        # Create user with Cognito sub
        user = User.objects.create_user(
            username=username,
            email=email,
            password='testpass123',
            cognito_sub=cognito_sub
        )
        
        # Retrieve user by Cognito sub
        retrieved_user = User.objects.get(cognito_sub=cognito_sub)
        
        # Verify the retrieved user is the same record
        self.assertEqual(user.id, retrieved_user.id)
        self.assertEqual(user.username, retrieved_user.username)
        self.assertEqual(user.email, retrieved_user.email)
        self.assertEqual(user.cognito_sub, retrieved_user.cognito_sub)
        self.assertEqual(user.cognito_sub, cognito_sub)
        
        # Clean up
        user.delete()

    @given(username=username_strategy, email=email_strategy)
    @settings(deadline=None)
    def test_user_has_uuid4_primary_key(self, username, email):
        """
        Test that user creation generates UUID4 primary key
        
        Validates that the id field is a valid UUID4
        """
        user = User.objects.create_user(
            username=username,
            email=email,
            password='testpass123'
        )
        
        # Verify id is a UUID
        self.assertIsInstance(user.id, uuid.UUID)
        
        # Verify it's a valid UUID4 (version 4)
        self.assertEqual(user.id.version, 4)
        
        # Verify it's not None
        self.assertIsNotNone(user.id)

    def test_create_user_with_valid_data(self):
        """Test creating a user with valid username, email, and password"""
        user = User.objects.create_user(
            username=self.username,
            email=self.email,
            password=self.password
        )
        
        self.assertEqual(user.username, self.username)
        self.assertEqual(user.email, self.email)
        self.assertTrue(user.check_password(self.password))
        self.assertIsNotNone(user.id)  # UUID4 should be auto-generated
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertIsNone(user.cognito_sub)

    def test_create_user_missing_username_raises_error(self):
        """Test that creating a user without username raises ValueError"""
        with self.assertRaises(ValueError) as context:
            User.objects.create_user(
                username='',
                email=self.email,
                password=self.password
            )
        
        self.assertEqual(str(context.exception), 'The Username field must be set')

    def test_create_user_missing_email_raises_error(self):
        """Test that creating a user without email raises ValueError"""
        with self.assertRaises(ValueError) as context:
            User.objects.create_user(
                username=self.username,
                email='',
                password=self.password
            )
        
        self.assertEqual(str(context.exception), 'The Email field must be set')

    def test_create_user_email_normalization(self):
        """Test that email is normalized to lowercase"""
        user = User.objects.create_user(
            username=self.username,
            email='Test@Example.COM',
            password=self.password
        )
        
        self.assertEqual(user.email, 'test@example.com')

    def test_create_user_with_extra_fields(self):
        """Test creating a user with extra fields"""
        user = User.objects.create_user(
            username=self.username,
            email=self.email,
            password=self.password,
            is_active=False,
            cognito_sub='cognito-123'
        )
        
        self.assertFalse(user.is_active)
        self.assertEqual(user.cognito_sub, 'cognito-123')

    def test_create_superuser_with_valid_data(self):
        """Test creating a superuser with valid data"""
        user = User.objects.create_superuser(
            username=self.username,
            email=self.email,
            password=self.password
        )
        
        self.assertEqual(user.username, self.username)
        self.assertEqual(user.email, self.email)
        self.assertTrue(user.check_password(self.password))
        self.assertTrue(user.is_active)
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)

    def test_create_superuser_with_is_staff_false_raises_error(self):
        """Test that creating a superuser with is_staff=False raises ValueError"""
        with self.assertRaises(ValueError) as context:
            User.objects.create_superuser(
                username=self.username,
                email=self.email,
                password=self.password,
                is_staff=False
            )
        
        self.assertEqual(str(context.exception), 'Superuser must have is_staff=True.')

    def test_create_superuser_with_is_superuser_false_raises_error(self):
        """Test that creating a superuser with is_superuser=False raises ValueError"""
        with self.assertRaises(ValueError) as context:
            User.objects.create_superuser(
                username=self.username,
                email=self.email,
                password=self.password,
                is_superuser=False
            )
        
        self.assertEqual(str(context.exception), 'Superuser must have is_superuser=True.')

    def test_user_string_representation(self):
        """Test that user string representation returns username"""
        user = User.objects.create_user(
            username=self.username,
            email=self.email,
            password=self.password
        )
        
        self.assertEqual(str(user), self.username)

    def test_user_uuid4_primary_key(self):
        """Test that user has UUID4 as primary key"""
        user = User.objects.create_user(
            username=self.username,
            email=self.email,
            password=self.password
        )
        
        self.assertIsNotNone(user.id)
        self.assertEqual(type(user.id).__name__, 'UUID')

    def test_create_user_duplicate_username_raises_error(self):
        """Test that creating a user with duplicate username raises ValidationError"""
        User.objects.create_user(
            username=self.username,
            email=self.email,
            password=self.password
        )
        
        with self.assertRaises(Exception):
            User.objects.create_user(
                username=self.username,
                email='different@example.com',
                password=self.password
            )

    def test_create_user_duplicate_email_raises_error(self):
        """Test that creating a user with duplicate email raises ValidationError"""
        User.objects.create_user(
            username=self.username,
            email=self.email,
            password=self.password
        )
        
        with self.assertRaises(Exception):
            User.objects.create_user(
                username='differentuser',
                email=self.email,
                password=self.password
            )


class SessionAuthenticationBackendTestCase(TestCase):
    """Test cases for SessionAuthenticationBackend class"""

    def setUp(self):
        """Set up test data"""
        self.username = 'testuser'
        self.email = 'test@example.com'
        self.password = 'testpass123'
        self.user = User.objects.create_user(
            username=self.username,
            email=self.email,
            password=self.password
        )

    def test_authenticate_with_valid_credentials(self):
        """Test authentication with valid username and password"""
        from accounts.authentication import SessionAuthenticationBackend
        
        backend = SessionAuthenticationBackend()
        user = backend.authenticate(
            request=None,
            username=self.username,
            password=self.password
        )
        
        self.assertEqual(user, self.user)

    def test_authenticate_with_invalid_password(self):
        """Test authentication with invalid password"""
        from accounts.authentication import SessionAuthenticationBackend
        
        backend = SessionAuthenticationBackend()
        user = backend.authenticate(
            request=None,
            username=self.username,
            password='wrongpassword'
        )
        
        self.assertIsNone(user)

    def test_authenticate_with_nonexistent_user(self):
        """Test authentication with nonexistent user"""
        from accounts.authentication import SessionAuthenticationBackend
        
        backend = SessionAuthenticationBackend()
        user = backend.authenticate(
            request=None,
            username='nonexistentuser',
            password=self.password
        )
        
        self.assertIsNone(user)

    def test_get_user_with_valid_id(self):
        """Test retrieving user by primary key"""
        from accounts.authentication import SessionAuthenticationBackend
        
        backend = SessionAuthenticationBackend()
        user = backend.get_user(self.user.id)
        
        self.assertEqual(user, self.user)

    def test_get_user_with_invalid_id(self):
        """Test retrieving user with invalid primary key"""
        from accounts.authentication import SessionAuthenticationBackend
        
        backend = SessionAuthenticationBackend()
        user = backend.get_user(uuid.uuid4())
        
        self.assertIsNone(user)

    def test_get_user_with_string_id(self):
        """Test retrieving user with string ID"""
        from accounts.authentication import SessionAuthenticationBackend
        
        backend = SessionAuthenticationBackend()
        user = backend.get_user(str(self.user.id))
        
        self.assertEqual(user, self.user)
