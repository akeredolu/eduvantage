# apps/authentication/utils/tenant.py

from contextvars import ContextVar
from typing import Optional

_current_tenant: ContextVar[Optional[object]] = ContextVar("current_tenant", default=None)


def get_current_tenant(request=None):
    """
    Returns the current tenant from request or thread-local context variable.
    """
    if request is not None and hasattr(request, "tenant"):
        return request.tenant
    return _current_tenant.get()


def set_current_tenant(tenant):
    """
    Sets the current tenant in context variable.
    """
    return _current_tenant.set(tenant)


def current_tenant(request=None):
    """
    Alias helper for get_current_tenant.
    """
    return get_current_tenant(request=request)
