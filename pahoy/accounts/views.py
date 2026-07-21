from django.conf import settings
from django.contrib.auth import get_user_model
from botocore.exceptions import ClientError
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

import boto3
from django.core.exceptions import ImproperlyConfigured

from .authentication import CognitoJWTAuthentication
from .serializers import LoginSerializer, RegisterSerializer, TokenRefreshSerializer


class LoginView(APIView):
    """Login endpoint for user authentication

    POST /accounts/login/
    - Accepts username (email) and password
    - Validates credentials using LoginSerializer
    - Generates JWT tokens for authenticated users
    - Returns access and refresh tokens in response

    Requires: AllowAny permission (no authentication required)
    Uses: SessionAuthentication for local user validation
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        """Handle user login

        Validates credentials, generates JWT tokens,
        and returns them in the response.
        """
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data['user']

        if not user.is_active:
            return Response(
                {'error': 'User account is inactive'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # Generate JWT tokens
        from rest_framework_simplejwt.tokens import RefreshToken
        refresh = RefreshToken.for_user(user)
        access = refresh.access_token

        return Response({
            'access': str(access),
            'refresh': str(refresh),
        })


class TokenRefreshView(APIView):
    """Token refresh endpoint

    POST /accounts/token/refresh/
    - Accepts refresh token
    - Validates refresh token using TokenRefreshSerializer
    - Returns new access token

    Requires: AllowAny permission (no authentication required)
    Uses: TokenRefreshSerializer for token validation
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        """Handle token refresh

        Validates the refresh token and returns a new access token.
        """
        serializer = TokenRefreshSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        return Response(serializer.validated_data)


class RegisterView(APIView):
    """User registration endpoint

    POST /accounts/register/
    - Accepts username, email, and password
    - Validates using RegisterSerializer
    - Registers user in AWS Cognito via boto3
    - Creates local user record
    - Returns success message

    Requires: AllowAny permission (no authentication required)
    Uses: RegisterSerializer for validation, boto3 for Cognito
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        """Handle user registration

        Validates input, registers user in Cognito via boto3,
        and creates local user record.
        """
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Extract validated data
        username = serializer.validated_data['username']
        email = serializer.validated_data['email']
        password = serializer.validated_data['password']

        # Register user in Cognito via boto3
        try:
            self._register_user_in_cognito(username, email, password)
        except ClientError as e:
            error_code = e.response.get('Code', 'UnknownError')
            error_message = e.response.get('Message', str(e))

            # Handle specific Cognito errors
            if error_code == 'UsernameExistsException':
                return Response(
                    {'error': 'A user with this username already exists in Cognito'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            elif error_code == 'InvalidPasswordException':
                return Response(
                    {'error': 'Password does not meet Cognito requirements'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            elif error_code == 'InvalidParameterException':
                return Response(
                    {'error': 'Invalid parameters provided'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            else:
                return Response(
                    {'error': f'Cognito registration failed: {error_message}'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )

        # Create local user record
        self._create_local_user(username, email)

        return Response(
            {'message': 'Registration successful'},
            status=status.HTTP_201_CREATED
        )

    def _register_user_in_cognito(self, username, email, password):
        """Register user in AWS Cognito

        Uses boto3 to call Cognito's AdminCreateUser API
        to create the user in the user pool.
        """
        cognito_client = boto3.client(
            'cognito-idp',
            region_name=settings.AWS_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
        )

        # AdminCreateUser creates a user in Cognito
        # We'll set temporary password and force change on first login
        response = cognito_client.admin_create_user(
            UserPoolId=settings.COGNITO_USER_POOL_ID,
            Username=email, # previously username
            UserAttributes=[
                {'Name': 'email', 'Value': email},
                {'Name': 'email_verified', 'Value': 'true'}
            ],
            TemporaryPassword=password,
            MessageAction='SUPPRESS'
        )

        # Set permanent password for the user
        cognito_client.admin_set_user_password(
            UserPoolId=settings.COGNITO_USER_POOL_ID,
            Username=email, # previously username
            Password=password,
            Permanent=True
        )

        return response

    def _create_local_user(self, username, email):
        """Create local user record

        Creates a local User model record after successful
        Cognito registration. This enables session authentication
        and local database operations.
        """
        User = get_user_model()

        # Create user with cognito_sub as username
        # The actual user data comes from Cognito
        user = User.objects.create_user(
            username=username,
            email=email,
            password=None  # Password is managed by Cognito
        )
        user.cognito_sub = username
        user.save()

        return user


class LogoutView(APIView):
    """Logout endpoint

    POST /accounts/logout/
    - Requires authentication via CognitoJWTAuthentication
    - Returns success message upon logout

    In a stateless JWT system, logout typically means
    the client stops using the token. This implementation
    returns a success message indicating the user has been
    logged out.
    """

    permission_classes = [IsAuthenticated]
    authentication_classes = [CognitoJWTAuthentication]

    def post(self, request):
        """Handle user logout

        Returns success message indicating user has been logged out.
        """
        return Response(
            {'message': 'Logged out successfully'},
            status=status.HTTP_200_OK
        )


class UserDetailView(APIView):
    """User detail endpoint

    GET /accounts/user/
    - Requires authentication via CognitoJWTAuthentication
    - Returns current user details
    - Requires IsAuthenticated permission

    Returns user details including:
    - id (UUID as string)
    - username
    - email
    - is_active
    - is_staff

    Requires: Authentication via CognitoJWTAuthentication
    Permission: IsAuthenticated
    """

    permission_classes = [IsAuthenticated]
    authentication_classes = [CognitoJWTAuthentication]

    def get(self, request):
        """Retrieve current user details

        Returns the authenticated user's information in a
        dictionary format with UUID converted to string.
        """
        user = request.user

        return Response({
            'id': str(user.id),
            'username': user.username,
            'email': user.email,
            'is_active': user.is_active,
            'is_staff': user.is_staff,
        })
