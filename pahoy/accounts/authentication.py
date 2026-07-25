from django.contrib.auth import authenticate

from .models import User


def authenticate_email(email, password):
    """Authenticate a user using a case-insensitive email lookup."""
    user = User.objects.filter(email__iexact=email).first()
    if user is None:
        return None

    return authenticate(email=user.email, password=password)
