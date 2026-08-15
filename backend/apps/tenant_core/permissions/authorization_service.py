from typing import Iterable

from apps.tenant_core.permissions.exceptions import MembershipInactiveException
from apps.tenant_core.permissions.permission_resolver import PermissionResolver


class AuthorizationService:
    """Core authorization engine for evaluating permission rules."""

    @staticmethod
    def has_permission(membership, permission_code: str) -> bool:
        """Evaluates whether a membership holds a specific permission code."""
        try:
            user_perms = PermissionResolver.get_permissions(membership)
            return permission_code in user_perms
        except MembershipInactiveException:
            return False

    @staticmethod
    def has_any_permission(membership, permission_codes: Iterable[str]) -> bool:
        """Evaluates whether a membership holds AT LEAST ONE of the target permissions."""
        try:
            user_perms = PermissionResolver.get_permissions(membership)
            return any(code in user_perms for code in permission_codes)
        except MembershipInactiveException:
            return False

    @staticmethod
    def has_all_permissions(membership, permission_codes: Iterable[str]) -> bool:
        """Evaluates whether a membership holds ALL of the target permissions."""
        try:
            user_perms = PermissionResolver.get_permissions(membership)
            return all(code in user_perms for code in permission_codes)
        except MembershipInactiveException:
            return False
