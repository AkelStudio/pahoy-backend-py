"""
Fixtures for authentication tests.

This module provides helper functions for creating test users
with consistent data for integration tests.
"""

from accounts.models import User


def create_regular_user(username, email, cognito_sub, password='Testpass123'):
    """Create a regular active user for testing.
    
    Args:
        username: Username for the user
        email: Email address for the user
        cognito_sub: Cognito sub identifier
        password: Password for the user (default: 'Testpass123')
    
    Returns:
        User: Created user instance
    """
    return User.objects.create_user(
        username=username,
        email=email,
        cognito_sub=cognito_sub,
        password=password
    )


def create_inactive_user(username, email, cognito_sub, password='Testpass123'):
    """Create an inactive user for testing.
    
    Args:
        username: Username for the user
        email: Email address for the user
        cognito_sub: Cognito sub identifier
        password: Password for the user (default: 'Testpass123')
    
    Returns:
        User: Created user instance with is_active=False
    """
    user = User.objects.create_user(
        username=username,
        email=email,
        cognito_sub=cognito_sub,
        password=password
    )
    user.is_active = False
    user.save()
    return user