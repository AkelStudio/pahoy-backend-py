from django.contrib.auth import login, logout
from django.views.decorators.csrf import csrf_exempt

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from .serializers import RegisterSerializer, LoginSerializer, UserSerializer
from .models import User


class RegisterView(APIView):
    """
    API view for user registration.

    Accepts username, email, password, and password_confirm fields.
    Returns 201 Created on success, 400 Bad Request on validation error.

    Request body:
        {
            "username": "string (required, unique)",
            "email": "string (required, valid email, unique)",
            "password": "string (required, min 8 chars)",
            "password_confirm": "string (required, must match password)"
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
            Response: 201 Created with user data on success
            Response: 400 Bad Request with errors on validation failure
        """
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(
                UserSerializer(user).data,
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """
    API view for user login.

    Accepts username and password fields.
    Returns 200 OK with user data on success, 401 Unauthorized on failure.

    Request body:
        {
            "username": "string (required)",
            "password": "string (required)"
        }

    POST /api/auth/login/
    """
    permission_classes = []  # Allow unauthenticated login

    def post(self, request):
        """
        Handle login request.

        Args:
            request: DRF Request object with username and password

        Returns:
            Response: 200 OK with user data on success
            Response: 401 Unauthorized on authentication failure
        """
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data["user"]
            login(request, user)
            return Response(UserSerializer(user).data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_401_UNAUTHORIZED)


class LogoutView(APIView):
    """
    API view for user logout.

    Requires active session (no request body needed).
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
            request: DRF Request object with active session

        Returns:
            Response: 200 OK on successful logout
        """
        logout(request)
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
        user = request.user

        password = request.data.get("password")
        new_email = request.data.get("new_email")
        new_email_confirm = request.data.get("new_email_confirm")

        if not password:
            return Response(
                {"password": "Current password is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not new_email:
            return Response(
                {"new_email": "New email is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not new_email_confirm:
            return Response(
                {"new_email_confirm": "Email confirmation is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if new_email != new_email_confirm:
            return Response(
                {"new_email_confirm": "Emails do not match"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not user.check_password(password):
            return Response(
                {"password": "Current password is incorrect"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user.email = new_email
            user.save()
        except Exception:
            return Response(
                {"new_email": "Email is already in use"},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(status=status.HTTP_200_OK)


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
        user = request.user

        current_password = request.data.get("current_password")
        new_password = request.data.get("new_password")
        new_password_confirm = request.data.get("new_password_confirm")

        if not current_password:
            return Response(
                {"current_password": "Current password is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not new_password:
            return Response(
                {"new_password": "New password is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not new_password_confirm:
            return Response(
                {"new_password_confirm": "Password confirmation is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if new_password != new_password_confirm:
            return Response(
                {"new_password_confirm": "Passwords do not match"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if len(new_password) < 8:
            return Response(
                {"new_password": "Password must be at least 8 characters"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not user.check_password(current_password):
            return Response(
                {"current_password": "Current password is incorrect"},
                status=status.HTTP_400_BAD_REQUEST
            )

        user.set_password(new_password)
        user.save()
        return Response(status=status.HTTP_200_OK)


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

    def delete(self, request):
        """
        Handle account deletion request.

        Args:
            request: DRF Request object with current password

        Returns:
            Response: 204 No Content on successful deletion
            Response: 400 Bad Request if password is incorrect
            Response: 401 Unauthorized if not authenticated
        """
        user = request.user
        password = request.data.get("password")

        if not password:
            return Response(
                {"password": "Current password is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not user.check_password(password):
            return Response(
                {"password": "Current password is incorrect"},
                status=status.HTTP_400_BAD_REQUEST
            )

        user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
