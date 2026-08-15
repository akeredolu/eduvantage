# apps/authentication/services/authorization_service.py

from apps.tenant_core.selectors import PermissionSelector


class AuthorizationService:
    """
    Central authorization gatekeeper for permission checks across the system.
    """

    @staticmethod
    def has_permission(
        membership,
        permission_code: str,
    ) -> bool:
        """
        Verify if a given tenant membership holds a specific permission code.
        """
        if not membership or not membership.is_active:
            return False

        permissions = PermissionSelector.user_permissions(membership)

        return any(
            rp.permission.code == permission_code
            for rp in permissions
        )
