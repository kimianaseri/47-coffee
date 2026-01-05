from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.sessions.models import Session
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import get_user_model
from .models import Profile

User = get_user_model()


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """
    Custom admin panel for managing users with phone number authentication.
    """

    model = User
    list_display = ("id", "phone_number", "type", "is_superuser", "is_staff", "is_active", "is_verified")
    list_filter = ("type", "is_superuser", "is_staff", "is_active", "is_verified")
    search_fields = ("phone_number",)
    ordering = ("-created_date",)
    readonly_fields = ("created_date", "updated_date")

    fieldsets = (
        (_("Authentication"), {"fields": ("phone_number", "password", "otp")}),
        (
            _("Permissions"),
            {"fields": ("is_staff", "is_active", "is_superuser", "is_verified")},
        ),
        (
            _("Group Permissions"),
            {"fields": ("groups", "user_permissions", "type")},
        ),
        (
            _("Important Dates"),
            {"fields": ("last_login", "created_date", "updated_date")},
        ),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "phone_number",
                    "password1",
                    "password2",
                    "is_staff",
                    "is_active",
                    "is_superuser",
                    "is_verified",
                    "type",
                ),
            },
        ),
    )


@admin.register(Profile)
class CustomProfileAdmin(admin.ModelAdmin):
    """
    Admin panel for managing user profiles.
    """
    list_display = ("id", "user", "first_name", "last_name", "phone_number")
    search_fields = ("user__phone_number", "first_name", "last_name", "phone_number")
    ordering = ("-created_date",)


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    """
    Admin panel for viewing session data.
    """
    def _session_data(self, obj):
        return obj.get_decoded()

    list_display = ["session_key", "_session_data", "expire_date"]
    readonly_fields = ["_session_data"]
