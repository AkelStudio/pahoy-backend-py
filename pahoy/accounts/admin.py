from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Custom admin configuration for the User model.
    
    This admin class extends Django's default UserAdmin to handle
    the custom User model with UUID primary key and additional fields.
    """
    
    # Fields to display in the user list view
    list_display = ("username", "email", "location", "is_staff", "is_admin", "is_active", "created_at")
    list_filter = ("is_staff", "is_admin", "is_active", "created_at")
    
    # Fields to search in the admin list view
    search_fields = ("username", "email")
    
    # Default ordering for the user list
    ordering = ("-created_at",)
    
    # Fieldset organization for the user change form
    fieldsets = (
        (None, {"fields": ("username", "password")}),
        ("Personal Info", {"fields": ("email", "location")}),
        ("Permissions", {"fields": ("is_staff", "is_admin", "is_active", "is_anonymous")}),
        ("Timestamps", {"fields": ("created_at", "updated_at")}),
    )
    
    # Fields for the user creation form (add form)
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("username", "email", "location", "password1", "password2"),
        }),
    )
    
    # Read-only fields in the change form
    readonly_fields = ("created_at", "updated_at")
    
    # Filter horizontal for many-to-many fields (if added later)
    filter_horizontal = ()
