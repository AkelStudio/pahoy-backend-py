from rest_framework import serializers

from .authentication import authenticate_email
from .models import User, username_no_whitespace_validator


class RegisterSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration requests.
    
    Handles validation of registration data including username uniqueness,
    email format, and password strength requirements.
    """
    
    username = serializers.CharField(
        error_messages={"unique": "Username is already in use"},
        validators=[username_no_whitespace_validator],
    )
    email = serializers.EmailField(
        error_messages={"unique": "Email is already in use"}
    )
    password = serializers.CharField(
        write_only=True,
        required=True,
        style={"input_type": "password"},
        min_length=8
    )
    
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        style={"input_type": "password"},
        label="Confirm Password"
    )
    
    class Meta:
        model = User
        fields = ("username", "email", "password", "password_confirm")
    
    def validate(self, attrs):
        """
        Validate registration data including password confirmation.
        
        Args:
            attrs: Dictionary of validated field values
            
        Returns:
            dict: Validated attributes if all checks pass
            
        Raises:
            ValidationError: If passwords don't match
        """
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError(
                {"password_confirm": "Passwords do not match"}
            )
        return attrs
    
    def validate_username(self, value):
        """
        Validate username uniqueness.
        
        Args:
            value: Username to validate
            
        Returns:
            str: Validated username
            
        Raises:
            ValidationError: If username already exists
        """
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("Username is already in use")
        return value
    
    def validate_email(self, value):
        """
        Validate email uniqueness.
        
        Args:
            value: Email to validate
            
        Returns:
            str: Validated email
            
        Raises:
            ValidationError: If email already exists
        """
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Email is already in use")
        return value
    
    def create(self, validated_data):
        """
        Create a new user with hashed password.
        
        Args:
            validated_data: Validated registration data
            
        Returns:
            User: Created user instance
        """
        validated_data.pop("password_confirm")
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    """
    Serializer for user login requests.
    
    Validates credentials and returns user information on success.
    """
    
    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True, write_only=True)
    
    def validate(self, attrs):
        """
        Validate login credentials.
        
        Uses Django's authenticate function to verify credentials
        against the custom user model with proper password hashing.
        
        Args:
            attrs: Dictionary with email and password
            
        Returns:
            dict: Validated attributes including user object
            
        Raises:
            ValidationError: If credentials are invalid
        """
        email = attrs.get("email")
        password = attrs.get("password")
        
        if not email or not password:
            raise serializers.ValidationError("Email and password are required")
        
        # Authenticate using a case-insensitive email lookup.
        user = authenticate_email(email, password)
        
        if user is None:
            raise serializers.ValidationError("Invalid credentials")
        
        if not user.is_active:
            raise serializers.ValidationError("Account is disabled")
        
        attrs["user"] = user
        return attrs


class UserSerializer(serializers.ModelSerializer):
    """
    Read-only serializer for user profile data.
    
    Excludes sensitive fields like password hash.
    """
    
    class Meta:
        model = User
        fields = ("id", "username", "email", "location", "is_staff", "is_active", "created_at")
        read_only_fields = fields


class UpdateLocationSerializer(serializers.Serializer):
    """
    Serializer for updating user location.
    
    Validates and updates the location field for the user's profile.
    """
    
    latitude = serializers.FloatField(
        required=True,
        label="Latitude"
    )
    longitude = serializers.FloatField(
        required=True,
        label="Longitude"
    )
    
    def validate_latitude(self, value):
        """
        Validate latitude value.
        
        Args:
            value: Latitude to validate
            
        Returns:
            float: Validated latitude
            
        Raises:
            ValidationError: If latitude is not between -90 and 90
        """
        if value < -90 or value > 90:
            raise serializers.ValidationError(
                "Latitude must be between -90 and 90"
            )
        return value
    
    def validate_longitude(self, value):
        """
        Validate longitude value.
        
        Args:
            value: Longitude to validate
            
        Returns:
            float: Validated longitude
            
        Raises:
            ValidationError: If longitude is not between -180 and 180
        """
        if value < -180 or value > 180:
            raise serializers.ValidationError(
                "Longitude must be between -180 and 180"
            )
        return value


class ChangeEmailSerializer(serializers.Serializer):
    """
    Serializer for email change requests.
    
    Validates password confirmation and email uniqueness.
    """
    
    password = serializers.CharField(
        required=True,
        write_only=True,
        style={"input_type": "password"},
        label="Current Password"
    )
    new_email = serializers.EmailField(
        required=True,
        error_messages={"unique": "Email is already in use"}
    )
    new_email_confirm = serializers.EmailField(
        required=True,
        label="Confirm Email"
    )
    
    def validate(self, attrs):
        """
        Validate email change data including password and email confirmation.
        
        Args:
            attrs: Dictionary of validated field values
            
        Returns:
            dict: Validated attributes if all checks pass
            
        Raises:
            ValidationError: If password is incorrect or emails don't match
        """
        password = attrs.get("password")
        new_email = attrs.get("new_email")
        new_email_confirm = attrs.get("new_email_confirm")
        
        # Validate password
        if not self.context.get("user"):
            raise serializers.ValidationError(
                {"password": "Current password is required"}
            )
        
        if not self.context["user"].check_password(password):
            raise serializers.ValidationError(
                {"password": "Current password is incorrect"}
            )
        
        # Validate email confirmation
        if new_email != new_email_confirm:
            raise serializers.ValidationError(
                {"new_email_confirm": "Emails do not match"}
            )
        
        return attrs
    
    def validate_new_email(self, value):
        """
        Validate email uniqueness.
        
        Args:
            value: Email to validate
            
        Returns:
            str: Validated email
            
        Raises:
            ValidationError: If email already exists
        """
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Email is already in use")
        return value


class ChangePasswordSerializer(serializers.Serializer):
    """
    Serializer for password change requests.
    
    Validates current password and new password confirmation.
    """
    
    current_password = serializers.CharField(
        required=True,
        write_only=True,
        style={"input_type": "password"},
        label="Current Password"
    )
    new_password = serializers.CharField(
        required=True,
        write_only=True,
        style={"input_type": "password"},
        min_length=8,
        label="New Password"
    )
    new_password_confirm = serializers.CharField(
        required=True,
        write_only=True,
        style={"input_type": "password"},
        label="Confirm New Password"
    )
    
    def validate(self, attrs):
        """
        Validate password change data including current password and new password confirmation.
        
        Args:
            attrs: Dictionary of validated field values
            
        Returns:
            dict: Validated attributes if all checks pass
            
        Raises:
            ValidationError: If password is incorrect or new passwords don't match
        """
        current_password = attrs.get("current_password")
        new_password = attrs.get("new_password")
        new_password_confirm = attrs.get("new_password_confirm")
        
        # Validate current password
        if not self.context.get("user"):
            raise serializers.ValidationError(
                {"current_password": "Current password is required"}
            )
        
        if not self.context["user"].check_password(current_password):
            raise serializers.ValidationError(
                {"current_password": "Current password is incorrect"}
            )
        
        # Validate new password confirmation
        if new_password != new_password_confirm:
            raise serializers.ValidationError(
                {"new_password_confirm": "Passwords do not match"}
            )
        
        return attrs


class DeleteUserSerializer(serializers.Serializer):
    """
    Serializer for user account deletion requests.
    
    Validates current password for confirmation.
    """
    
    password = serializers.CharField(
        required=True,
        write_only=True,
        style={"input_type": "password"},
        label="Current Password"
    )
    
    def validate(self, attrs):
        """
        Validate deletion password.
        
        Args:
            attrs: Dictionary of validated field values
            
        Returns:
            dict: Validated attributes if password is correct
            
        Raises:
            ValidationError: If password is incorrect
        """
        password = attrs.get("password")
        
        if not self.context.get("user"):
            raise serializers.ValidationError(
                {"password": "Current password is required"}
            )
        
        if not self.context["user"].check_password(password):
            raise serializers.ValidationError(
                {"password": "Current password is incorrect"}
            )
        
        return attrs


class TokenObtainSerializer(serializers.Serializer):
    """
    Serializer for token obtain requests.
    
    Validates email and password for token generation.
    """
    
    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True, write_only=True)
    
    def validate(self, attrs):
        """
        Validate login credentials for token generation.
        
        Args:
            attrs: Dictionary with email and password
            
        Returns:
            dict: Validated attributes
            
        Raises:
            ValidationError: If credentials are invalid
        """
        email = attrs.get("email")
        password = attrs.get("password")
        
        if not email or not password:
            raise serializers.ValidationError("Email and password are required")
        
        return attrs


class TokenRefreshSerializer(serializers.Serializer):
    """
    Serializer for token refresh requests.
    
    Validates existing token for refresh.
    """
    
    token = serializers.CharField(required=True)
    
    def validate_token(self, value):
        """
        Validate token exists.
        
        Args:
            value: Token string to validate
            
        Returns:
            str: Validated token
            
        Raises:
            ValidationError: If token doesn't exist
        """
        from rest_framework.authtoken.models import Token
        
        if not Token.objects.filter(key=value).exists():
            raise serializers.ValidationError("Invalid token")
        
        return value


class TokenLogoutSerializer(serializers.Serializer):
    """
    Serializer for token logout requests.
    
    Validates token for deletion.
    """
    
    token = serializers.CharField(required=True)
    
    def validate_token(self, value):
        """
        Validate token exists.
        
        Args:
            value: Token string to validate
            
        Returns:
            str: Validated token
            
        Raises:
            ValidationError: If token doesn't exist
        """
        from rest_framework.authtoken.models import Token
        
        if not Token.objects.filter(key=value).exists():
            raise serializers.ValidationError("Invalid token")
        
        return value
