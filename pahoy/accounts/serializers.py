from django.contrib.auth import authenticate
from rest_framework import serializers


class LoginSerializer(serializers.Serializer):
    """Serializer for user login authentication

    Validates username and password credentials and returns
    the authenticated user object on success.
    """
    username = serializers.CharField(max_length=150, required=True)
    password = serializers.CharField(max_length=128, required=True, write_only=True)

    def validate(self, attrs):
        """Validate username and password credentials

        Uses Django's authentication system to verify credentials.
        Returns user object in validated_data on success.
        Raises ValidationError on failure.
        """
        username = attrs.get('username')
        password = attrs.get('password')

        # Validate both fields are present
        if not username or not password:
            raise serializers.ValidationError(
                'Both username and password are required'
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
