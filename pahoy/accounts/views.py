from django.contrib.auth import login, logout
from django.views.decorators.csrf import csrf_exempt

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.authtoken.models import Token

from django.contrib.gis.geos import Point

from .authentication import authenticate_email
from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    UserSerializer,
    UpdateLocationSerializer,
    ChangeEmailSerializer,
    ChangePasswordSerializer,
    DeleteUserSerializer,
)


class RegisterView(APIView):
    """
    API view for user registration.

    Accepts username, email, password, and password_confirm fields.
    Returns 201 Created with user data and an authentication token on
    success, 400 Bad Request on validation error.

    Request body:
        {
            "username": "string (required, unique)",
            "email": "string (required, valid email, unique)",
            "password": "string (required, min 8 chars)",
            "password_confirm": "string (required, must match password)"
        }

    Successful response:
        {
            "user": { ... },
            "token": "string"
        }

    POST /api/auth/register/
    """
    permission_classes = []  # Allow unauthenticated registration

    def post(self, request):
        """
        Handle user registration request.

        Args:
            request: DRF Request object with validated data

        Returns:
            Response: 201 Created with user data and token on success
            Response: 400 Bad Request with errors on validation failure
        """
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token, _ = Token.objects.get_or_create(user=user)
            return Response(
                {
                    "user": UserSerializer(user).data,
                    "token": token.key,
                },
                status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """
    API view for user login.

    Accepts email and password fields.
    Returns 200 OK with user data on success, 401 Unauthorized on failure.

    Request body:
        {
            "email": "string (required)",
            "password": "string (required)"
        }

    POST /api/auth/login/
    """
    permission_classes = []  # Allow unauthenticated login

    def post(self, request):
        """
        Handle login request.

        Args:
            request: DRF Request object with email and password

        Returns:
            Response: 200 OK with user data on success
            Response: 401 Unauthorized on authentication failure
        """
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data["user"]
            login(request, user)
            
            # Get or create token for API authentication
            token, created = Token.objects.get_or_create(user=user)
            
            return Response(
                {
                    "user": UserSerializer(user).data,
                    "token": token.key
                },
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_401_UNAUTHORIZED)


class LogoutView(APIView):
    """
    API view for user logout.

    Requires active session or token.
    Returns 200 OK on success.

    POST /api/auth/logout/
    """
    authentication_classes = []
    permission_classes = []

    @csrf_exempt
    def post(self, request):
        """
        Handle logout request.

        Args:
            request: DRF Request object with active session or token

        Returns:
            Response: 200 OK on successful logout
        """
        logout(request)
        
        # Also delete token if present
        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if auth_header.startswith("Token "):
            token_key = auth_header.split(" ")[1]
            try:
                Token.objects.get(key=token_key).delete()
            except Token.DoesNotExist:
                pass
        
        return Response(status=status.HTTP_200_OK)


class UserDetailView(APIView):
    """
    API view for retrieving authenticated user profile.

    Requires authentication via session. No request body needed.
    Returns 200 OK with user data, or 401 Unauthorized if not authenticated.

    GET /api/auth/user/
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Handle user profile retrieval request.

        Args:
            request: DRF Request object with authenticated user

        Returns:
            Response: 200 OK with user data
            Response: 401 Unauthorized if not authenticated
        """
        user = request.user
        return Response(UserSerializer(user).data, status=status.HTTP_200_OK)


class ChangeEmailView(APIView):
    """
    API view for changing user email.

    Requires authenticated session.
    Returns 200 OK on success, 400 Bad Request on validation error, 401 Unauthorized if not authenticated.

    Request body:
        {
            "password": "string (required, current password for verification)",
            "new_email": "string (required, valid email, unique)",
            "new_email_confirm": "string (required, must match new_email)"
        }

    POST /api/auth/change-email/
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """
        Handle email change request.

        Args:
            request: DRF Request object with password and new email

        Returns:
            Response: 200 OK on successful email change
            Response: 400 Bad Request with errors on validation failure
            Response: 401 Unauthorized if not authenticated
        """
        serializer = ChangeEmailSerializer(
            data=request.data,
            context={"user": request.user}
        )
        if serializer.is_valid():
            user = request.user
            user.email = serializer.validated_data["new_email"]
            user.save()
            return Response(status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ChangePasswordView(APIView):
    """
    API view for changing user password.

    Requires authenticated session.
    Returns 200 OK on success, 400 Bad Request on validation error, 401 Unauthorized if not authenticated.

    Request body:
        {
            "current_password": "string (required, current password)",
            "new_password": "string (required, min 8 chars)",
            "new_password_confirm": "string (required, must match new_password)"
        }

    POST /api/auth/change-password/
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """
        Handle password change request.

        Args:
            request: DRF Request object with current and new password

        Returns:
            Response: 200 OK on successful password change
            Response: 400 Bad Request with errors on validation failure
            Response: 401 Unauthorized if not authenticated
        """
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={"user": request.user}
        )
        if serializer.is_valid():
            user = request.user
            user.set_password(serializer.validated_data["new_password"])
            user.save()
            return Response(status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateLocationView(APIView):
    """
    API view for updating user location.

    Requires authenticated session. Updates the user's profile location.
    Returns 200 OK on success, 400 Bad Request on validation error, 401 Unauthorized if not authenticated.

    Request body:
        {
            "latitude": "float (required, -90 to 90)",
            "longitude": "float (required, -180 to 180)"
        }

    PATCH /api/auth/update-location/
    """
    permission_classes = [IsAuthenticated]

    def patch(self, request):
        """
        Handle location update request.

        Args:
            request: DRF Request object with latitude and longitude

        Returns:
            Response: 200 OK on successful location update
            Response: 400 Bad Request with errors on validation failure
            Response: 401 Unauthorized if not authenticated
        """
        serializer = UpdateLocationSerializer(data=request.data)
        
        if serializer.is_valid():
            latitude = serializer.validated_data["latitude"]
            longitude = serializer.validated_data["longitude"]
            
            # Update user's profile location
            user = request.user
            user.location = Point(longitude, latitude, srid=4326)
            user.save()
            
            return Response(
                UserSerializer(user).data,
                status=status.HTTP_200_OK
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteUserView(APIView):
    """
    API view for deleting user account.

    Requires authenticated session and current password for confirmation.
    Returns 204 No Content on success, 400 Bad Request on validation error, 401 Unauthorized if not authenticated.

    Request body:
        {
            "password": "string (required, current password for confirmation)"
        }

    DELETE /api/auth/delete-account/
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """
        Handle account deletion request.

        Args:
            request: DRF Request object with current password

        Returns:
            Response: 204 No Content on successful deletion
            Response: 400 Bad Request if password is incorrect
            Response: 401 Unauthorized if not authenticated
        """
        serializer = DeleteUserSerializer(
            data=request.data,
            context={"user": request.user}
        )
        if serializer.is_valid():
            user = request.user
            user.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TokenObtainView(APIView):
    """
    API view for obtaining authentication token.

    Returns 200 OK with token and user details on success,
    400 Bad Request on validation error, 401 Unauthorized if credentials invalid.

    Request body:
        {
            "email": "string (required, valid email)",
            "password": "string (required)"
        }

    POST /api/auth/token/obtain/
    """
    permission_classes = []

    def post(self, request):
        """
        Handle token obtain request.

        Args:
            request: DRF Request object with email and password

        Returns:
            Response: 200 OK with token and user details on success
            Response: 400 Bad Request with errors on validation failure
            Response: 401 Unauthorized if credentials invalid
        """
        from .serializers import TokenObtainSerializer

        serializer = TokenObtainSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]

        user = authenticate_email(email, password)
        if user is None:
            return Response(
                {"detail": "Invalid credentials"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        token, created = Token.objects.get_or_create(user=user)

        return Response(
            {
                "token": token.key,
                "user": UserSerializer(user).data
            },
            status=status.HTTP_200_OK
        )


class TokenRefreshView(APIView):
    """
    API view for refreshing authentication token.

    Returns 200 OK with new token on success,
    400 Bad Request on validation error, 401 Unauthorized if token invalid.

    Request body:
        {
            "token": "string (required, existing token)"
        }

    POST /api/auth/token/refresh/
    """
    permission_classes = []

    def post(self, request):
        """
        Handle token refresh request.

        Args:
            request: DRF Request object with existing token

        Returns:
            Response: 200 OK with new token
            Response: 400 Bad Request if token invalid
            Response: 401 Unauthorized if token expired or invalid
        """
        from .serializers import TokenRefreshSerializer

        serializer = TokenRefreshSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        token_key = serializer.validated_data["token"]
        
        try:
            token = Token.objects.get(key=token_key)
            # Regenerate token
            token.delete()
            new_token = Token.objects.create(user=token.user)
            
            return Response(
                {
                    "token": new_token.key,
                    "user": UserSerializer(token.user).data
                },
                status=status.HTTP_200_OK
            )
        except Token.DoesNotExist:
            return Response(
                {"detail": "Invalid token"},
                status=status.HTTP_401_UNAUTHORIZED
            )


class TokenLogoutView(APIView):
    """
    API view for destroying (logging out) authentication token.

    Returns 200 OK on successful logout,
    400 Bad Request on validation error, 401 Unauthorized if token invalid.

    Request body:
        {
            "token": "string (required, existing token)"
        }

    POST /api/auth/token/logout/
    """
    permission_classes = []

    def post(self, request):
        """
        Handle token logout request.

        Args:
            request: DRF Request object with token to destroy

        Returns:
            Response: 200 OK on successful logout
            Response: 400 Bad Request if token invalid
            Response: 401 Unauthorized if token expired or invalid
        """
        from .serializers import TokenLogoutSerializer

        serializer = TokenLogoutSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        token_key = serializer.validated_data["token"]
        
        try:
            token = Token.objects.get(key=token_key)
            token.delete()
            
            return Response(
                {"detail": "Successfully logged out"},
                status=status.HTTP_200_OK
            )
        except Token.DoesNotExist:
            return Response(
                {"detail": "Invalid token"},
                status=status.HTTP_401_UNAUTHORIZED
            )
