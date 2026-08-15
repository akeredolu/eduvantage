# apps/authentication/services/tenant_authentication_service.py

from django.contrib.auth import authenticate
from apps.tenant_core.services import user_has_active_membership


class TenantAuthenticationService:
    """
    Handles tenant-aware authentication.
    Acts as the primary gatekeeper ensuring credentials match AND 
    the user possesses an active TenantMembership in the target tenant.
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
        Authenticate user credentials and enforce active tenant membership.
        """
        # Step 1: Validate credentials against Django authentication backends
        user = authenticate(
            request=request,
            email=email,
            password=password,
        )

        if user is None:
            return None

        # Step 2: If a tenant context is active, verify active membership
        if tenant is not None:
            has_access = user_has_active_membership(user=user, tenant=tenant)
            if not has_access:
                # User credentials are valid, but they do not belong to this institution
                return None

        return user

