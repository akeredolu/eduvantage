# apps/tenant_core/selectors/permission_selector.py

from apps.tenant_core.models import RolePermission


class PermissionSelector:
    """
    Read queries for retrieving role and user permissions.
    """

    @staticmethod
    def permissions_for_role(role):
        """
        Fetch all permissions assigned to a specific role.
        """
        return RolePermission.objects.filter(
            role=role
        ).select_related("permission")

    @staticmethod
    def user_permissions(membership):
        """
        Fetch all permissions granted to a user via their active tenant membership role.
        """
        return RolePermission.objects.filter(
            role=membership.role
        ).select_related("permission")
