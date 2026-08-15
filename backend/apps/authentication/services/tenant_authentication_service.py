# apps/authentication/services/tenant_authentication_service.py

from django.contrib.auth import authenticate
from apps.tenant_core.models import TenantMembership


class TenantAuthenticationService:
    """
    Handles tenant-aware authentication operations.
    Performs identity authentication while enforcing tenant membership boundaries.
    """

    @staticmethod
    def authenticate(
        *,
        request,
        tenant,
        email: str,
        password: str,
    ):
        """
        Authenticate a user within a specific tenant context.
        """
        # Step 1: Verify user identity (email/password)
        user = authenticate(
            request=request,
            email=email,
            password=password,
        )

        if user is None:
            return None

        # Step 2: Enforce active membership within the specified tenant context
        if tenant is not None:
            is_active_member = TenantMembership.objects.filter(
                user=user,
                tenant=tenant,
                is_active=True,
            ).exists()

            if not is_active_member:
                return None

        return user
