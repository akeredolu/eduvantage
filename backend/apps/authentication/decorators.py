# apps/authentication/decorators.py

from functools import wraps
from django.core.exceptions import PermissionDenied


def permission_required(permission: str):
    """
    Decorator for views that checks whether the current request context holds
    the required permission code.
    """

    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if (
                not hasattr(request, "context")
                or permission not in request.context.permissions
            ):
                raise PermissionDenied()
            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator
