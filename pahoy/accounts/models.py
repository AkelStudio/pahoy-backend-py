import uuid
from django.contrib.gis.db import models
from django.contrib.gis.geos import Point
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.core.validators import RegexValidator


username_no_whitespace_validator = RegexValidator(
    regex=r"^\S+$",
    message="Username cannot contain whitespace.",
)


class UserManager(BaseUserManager):
    def create_user(self, username, email, password=None, **extra_fields):
        """Creates and returns a regular user."""
        if not username:
            raise ValueError("The Username field must be set")
        if not email:
            raise ValueError("The Email field must be set")
        email = self.normalize_email(email)
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_anonymous_user(self, password=None, **extra_fields):
        """Creates and returns an anonymous user."""

        username = uuid.uuid4()
        user = self.model(
            username=username,
            email=f"{username}@pahoy.online",
            is_active=False,
            is_anonymous=True,
            **extra_fields
            )
        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(self, username, email, password=None, **extra_fields):
        """Creates and returns a superuser."""
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_admin", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_admin") is not True:
            raise ValueError("Superuser must have is_admin=True.")

        return self.create_user(username, email, password, **extra_fields)


class User(AbstractBaseUser):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text="UUID4 primary key for the user"
    )
    username = models.CharField(
        max_length=150,
        unique=True,
        validators=[username_no_whitespace_validator],
        help_text="Unique username without whitespace"
    )
    email = models.EmailField(
        unique=True,
        help_text="Unique email address for the user"
    )
    location = models.PointField(
        srid=4326,
        db_index=True,
        geography=True,
        default=Point(0, 0, srid=4326)
        ) 
    # Password field is inherited from AbstractBaseUser and handled by Django
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the user was created"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp when the user was last updated"
    )
    # last_login already included in AbstractBaseUser
    is_staff = models.BooleanField(
        default=False,
        help_text="Designates whether the user can access the admin site"
    )
    is_admin = models.BooleanField(
        default=False,
        help_text="Designates whether the user has admin privileges"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Designates whether the user account is active"
    )
    is_anonymous = models.BooleanField(
        default=False,
        help_text="Designates whether the user is anonymous"
    )

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(username__regex=r"\s"),
                name="user_username_no_whitespace",
            ),
        ]
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self):
        """String representation of the user."""
        return self.username

    def has_perm(self, perm, obj=None):
        """
        Check if the user has a specific permission.

        Args:
            perm: Permission string to check
            obj: Optional object to check permission against

        Returns:
            bool: True if the user has the permission
        """
        return True

    def has_module_perms(self, app_label):
        """
        Check if the user has permissions for a specific app.

        Args:
            app_label: The application label to check

        Returns:
            bool: True if the user has module permissions
        """
        return True
