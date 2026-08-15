# apps/authentication/admin.py

from django.contrib import admin
from apps.authentication.models import UserSession


@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "ip_address",
        "browser",
        "operating_system",
        "is_active",
        "created_at",
        "last_activity",  # 👈 Changed from last_activity_at
    )
    list_filter = ("is_active", "browser", "operating_system", "created_at")
    search_fields = ("user__email", "ip_address", "session_key")
    readonly_fields = (
        "user",
        "session_key",
        "ip_address",
        "user_agent",
        "browser",
        "browser_version",
        "operating_system",
        "device_type",
        "device_name",
        "created_at",
        "last_activity",  # 👈 Changed from last_activity_at
        "expires_at",
    )

    def has_add_permission(self, request):
        return False