"""Custom exceptions for the Enterprise RBAC Authorization Engine."""


class RBACException(Exception):
    """Base exception for all RBAC-related errors."""

    pass


class MembershipInactiveException(RBACException):
    """Raised when an operation is performed on an inactive or non-existent membership."""

    pass


class RoleNotFoundException(RBACException):
    """Raised when a specified role cannot be resolved."""

    pass


class PermissionDeniedException(RBACException):
    """Raised when access is denied due to insufficient permissions."""

    def __init__(
        self,
        message: str = "Permission denied.",
        permission_code: str | None = None,
    ):
        super().__init__(message)
        self.permission_code = permission_code
