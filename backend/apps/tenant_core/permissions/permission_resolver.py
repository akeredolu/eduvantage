from typing import Set

from apps.tenant_core.permissions.cache import PermissionCache
from apps.tenant_core.permissions.exceptions import MembershipInactiveException


class PermissionResolver:
    """Resolves permission code sets from database models and caches."""

    @staticmethod
    def get_permissions(membership, use_cache: bool = True) -> Set[str]:
        """
        Resolves and returns a set of permission codes (strings) for a membership.
        Traverses: Membership -> Role -> RolePermission -> Permission.code
        """
        if not membership or not getattr(membership, "is_active", True):
            raise MembershipInactiveException("Membership is inactive or invalid.")

        membership_id = str(membership.id)

        if use_cache:
            cached_perms = PermissionCache.get_permissions(membership_id)
            if cached_perms is not None:
                return cached_perms

        if not membership.role:
            permissions: Set[str] = set()
        else:
            # Query active permissions associated with the role
            permissions = set(
                membership.role.role_permissions.filter(
                    permission__is_active=True
                ).values_list("permission__code", flat=True)
            )

        if use_cache:
            PermissionCache.set_permissions(membership_id, permissions)

        return permissions
