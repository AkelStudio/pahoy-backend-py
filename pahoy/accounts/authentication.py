import requests

import jwt
from jwt.algorithms import RSAAlgorithm

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed


class CognitoJWTAuthentication(BaseAuthentication):
    """AWS Cognito JWT Authentication"""

    def authenticate(self, request):
        """Validate JWT token from Cognito

        Returns (user, token) if authentication succeeds.
        Raises AuthenticationFailed for invalid/expired tokens.
        """
        auth_header = request.META.get('HTTP_AUTHORIZATION')

        if not auth_header:
            return None

        auth_parts = auth_header.split()
        if len(auth_parts) != 2 or auth_parts[0].lower() != 'bearer':
            raise AuthenticationFailed(
                'Invalid authorization header format'
            )

        token = auth_parts[1]

        try:
            unverified_header = jwt.get_unverified_header(token)
            kid = unverified_header.get('kid')

            if not kid:
                raise AuthenticationFailed(
                    'Token header missing key ID'
                )

            jwks = self._get_jwks()

            rsa_key = None
            for key in jwks['keys']:
                if key['kid'] == kid:
                    rsa_key = RSAAlgorithm.from_jwk(key)
                    break

            if not rsa_key:
                raise AuthenticationFailed(
                    'Unable to find matching key'
                )

            payload = jwt.decode(
                token,
                rsa_key,
                algorithms=['RS256'],
                audience=settings.COGNITO_USER_POOL_CLIENT_ID,
                options={"verify_exp": True}
            )

            user = self._get_or_create_user(payload)

            return (user, token)

        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed('Token has expired')
        except jwt.InvalidTokenError as e:
            raise AuthenticationFailed(f'Invalid token: {e}')
        except requests.exceptions.RequestException as e:
            raise AuthenticationFailed(
                f'Unable to fetch JWKS from Cognito: {e}'
            )

    def _get_jwks(self):
        """Fetch JWKS from Cognito"""
        jwks_url = (
            f'https://cognito-idp.{settings.AWS_REGION}.'
            f'amazonaws.com/{settings.COGNITO_USER_POOL_ID}/'
            f'.well-known/jwks.json'
        )
        response = requests.get(jwks_url)
        response.raise_for_status()
        return response.json()

    def _get_or_create_user(self, payload):
        """Retrieve or create user from Cognito token

        Extracts user information from token payload and either retrieves
        existing user or creates a new one.
        """
        User = get_user_model()
        cognito_sub = payload.get('sub')
        username = payload.get('username') or payload.get('cognito:username')
        email = payload.get('email')

        if not cognito_sub:
            raise AuthenticationFailed(
                'Token missing required sub claim'
            )

        try:
            user = User.objects.get(cognito_sub=cognito_sub)
        except User.DoesNotExist:
            user = User.objects.create_user(
                username=username,
                email=email,
                cognito_sub=cognito_sub
            )

        return user


class SessionAuthenticationBackend(ModelBackend):
    """Custom authentication backend for session-based authentication

    Extends Django's ModelBackend to work with the custom User model.
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        """Validate credentials and return User or None"""
        User = get_user_model()
        try:
            user = User.objects.get(username=username)
            if user.check_password(password):
                return user
        except User.DoesNotExist:
            return None

    def get_user(self, user_id):
        """Retrieve user by primary key"""
        User = get_user_model()
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None
