from functools import wraps
from typing import Callable, Iterable, Union

from apps.tenant_core.permissions.exceptions import PermissionDeniedException
from apps.tenant_core.permissions.permission_checker import PermissionChecker


def require_permission(permission: Union[str, Iterable[str]], require_all: bool = False):
    """
    Decorator for view functions. Assumes request has an attached active `membership` object.

    Usage:
        @require_permission("student.create")
        def my_view(request): ...

        @require_permission(["student.edit", "student.delete"], require_all=False)
        def my_view(request): ...
    """
    def decorator(view_func: Callable):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            membership = getattr(request, "membership", None)

            if isinstance(permission, str):
                allowed = PermissionChecker.can(membership, permission)
                missing_perm = permission
            elif require_all:
                allowed = PermissionChecker.can_all(membership, permission)
                missing_perm = ", ".join(permission)
            else:
                allowed = PermissionChecker.can_any(membership, permission)
                missing_perm = ", ".join(permission)

            if not allowed:
                raise PermissionDeniedException(
                    message=f"Access denied. Missing required permission(s): {missing_perm}",
                    permission_code=permission if isinstance(permission, str) else None,
                )

            return view_func(request, *args, **kwargs)

        return _wrapped_view

    return decorator
