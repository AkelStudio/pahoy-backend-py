from django.contrib.auth import authenticate, get_user_model
from rest_framework import serializers


class LoginSerializer(serializers.Serializer):
    """Serializer for user login authentication

    Validates username and password credentials and returns
    the authenticated user object on success.
    """
    username = serializers.CharField(max_length=150, required=True)
    email = serializers.EmailField(required=True)
    password = serializers.CharField(max_length=128, required=True, write_only=True)

    def validate(self, attrs):
        """Validate username and password credentials

        Uses Django's authentication system to verify credentials.
        Returns user object in validated_data on success.
        Raises ValidationError on failure.
        """
        username = attrs.get('username')
        email = attrs.get('email')
        password = attrs.get('password')

        # Validate both fields are present
        if not username or not password:
            raise serializers.ValidationError(
                'Both username, email and password are required'
            )

        # Authenticate user using Django's authentication system
        user = authenticate(username=username, password=password)

        if not user:
            raise serializers.ValidationError(
                'Invalid credentials'
            )

        # Check if user is active
        if not user.is_active:
            raise serializers.ValidationError(
                'User account is not active'
            )

        # Store user object in validated_data
        attrs['user'] = user
        return attrs


class RegisterSerializer(serializers.Serializer):
    """Serializer for user registration

    Validates username, email, and password fields.
    The actual Cognito registration is handled in the view layer.
    """
    username = serializers.CharField(max_length=150, required=True)
    email = serializers.EmailField(required=True)
    password = serializers.CharField(max_length=128, required=True, write_only=True)

    def validate_username(self, value):
        """Validate username format and requirements"""
        if not value:
            raise serializers.ValidationError('Username is required')
        if len(value) < 3:
            raise serializers.ValidationError('Username must be at least 3 characters')
        if not value.isalnum():
            raise serializers.ValidationError('Username must contain only alphanumeric characters')
        return value

    def validate_email(self, value):
        """Validate email format"""
        if not value:
            raise serializers.ValidationError('Email is required')
        return value.lower()

    def validate_password(self, value):
        """Validate password requirements"""
        if not value:
            raise serializers.ValidationError('Password is required')
        if len(value) < 8:
            raise serializers.ValidationError('Password must be at least 8 characters')
        if not any(c.isupper() for c in value):
            raise serializers.ValidationError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in value):
            raise serializers.ValidationError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in value):
            raise serializers.ValidationError('Password must contain at least one digit')
        return value

    def validate(self, attrs):
        """Cross-field validation"""
        username = attrs.get('username')
        email = attrs.get('email')

        # Check if username already exists
        User = get_user_model()
        if User.objects.filter(username=username).exists():
            raise serializers.ValidationError({'username': 'This username is already taken'})

        # Check if email already exists
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError({'email': 'This email is already registered'})

        return attrs

    def create(self, validated_data):
        """Create user in Cognito (actual implementation in view)"""
        # This serializer only validates - the actual registration happens in the view
        # via boto3 calls to AWS Cognito
        return validated_data


class TokenRefreshSerializer(serializers.Serializer):
    """Serializer for JWT token refresh

    Validates a refresh token and returns a new access token.
    Uses djangorestframework-simplejwt's RefreshToken class
    to handle token validation and refresh.
    """
    refresh = serializers.CharField(required=True)

    def validate(self, attrs):
        """Validate refresh token and return new access token

        Uses RefreshToken class to verify the refresh token
        and generate a new access token.
        Raises ValidationError on invalid token.
        """
        from rest_framework_simplejwt.tokens import RefreshToken

        refresh_token = attrs.get('refresh')

        if not refresh_token:
            raise serializers.ValidationError(
                'Refresh token is required'
            )

        try:
            # Validate refresh token and get new access token
            refresh = RefreshToken(refresh_token)
            access = str(refresh.access_token)

            attrs['access'] = access
            return attrs
        except Exception as e:
            raise serializers.ValidationError(
                f'Invalid refresh token: {str(e)}'
            )
