from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    """Admin configuration for the custom User model with UUID primary key."""

    # Display fields in list view
    list_display = ('username', 'email', 'is_active', 'is_staff', 'date_joined')
    search_fields = ('username', 'email')

    # Fieldsets for detailed view
    fieldsets = (
        (None, {'fields': ('username', )}), # 'password_hash'
        (_('Personal info'), {'fields': ('email',)}),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        (_('Important dates'), {'fields': ('last_login', 'date_joined', 'updated_at')}),
        (_('Cognito Integration'), {'fields': ('cognito_sub',)}),
    )

    # Add fieldsets for creating new users
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password_hash'),
        }),
    )

    # Read-only fields for sensitive data
    readonly_fields = ('id', 'date_joined', 'last_login', 'updated_at', 'cognito_sub')

    # Ordering in list view
    ordering = ('-date_joined',)
    list_filter = ('is_staff', 'is_active', 'is_superuser', 'date_joined')
