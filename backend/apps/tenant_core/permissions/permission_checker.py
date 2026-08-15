from typing import Iterable

from apps.tenant_core.permissions.authorization_service import AuthorizationService
from apps.tenant_core.permissions.exceptions import PermissionDeniedException


class PermissionChecker:
    """High-level semantic interface for enforcing permission rules."""

    @staticmethod
    def can(membership, permission_code: str) -> bool:
        """Returns True if the membership has the requested permission, False otherwise."""
        return AuthorizationService.has_permission(membership, permission_code)

    @staticmethod
    def can_any(membership, permission_codes: Iterable[str]) -> bool:
        """Returns True if the membership has any of the requested permissions."""
        return AuthorizationService.has_any_permission(membership, permission_codes)

    @staticmethod
    def can_all(membership, permission_codes: Iterable[str]) -> bool:
        """Returns True if the membership has all of the requested permissions."""
        return AuthorizationService.has_all_permissions(membership, permission_codes)

    @classmethod
    def enforce(cls, membership, permission_code: str) -> None:
        """
        Enforces a permission check.
        Raises PermissionDeniedException directly if permission check fails.
        """
        if not cls.can(membership, permission_code):
            raise PermissionDeniedException(
                message=f"Missing required permission: '{permission_code}'.",
                permission_code=permission_code,
            )
