# apps/tenant_core/services/permission_service.py

from apps.tenant_core.models import (
    Permission,
    RolePermission,
)


class PermissionService:
    """
    Management operations for granting and revoking role permissions.
    """

    @staticmethod
    def assign_permission(
        role,
        permission,
    ):
        """
        Assign a permission to a role idempotently.
        """
        return RolePermission.objects.get_or_create(
            role=role,
            permission=permission,
        )

    @staticmethod
    def revoke_permission(
        role,
        permission,
    ):
        """
        Revoke a permission from a role.
        """
        RolePermission.objects.filter(
            role=role,
            permission=permission,
        ).delete()
