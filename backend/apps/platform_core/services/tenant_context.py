from contextvars import ContextVar
from typing import Optional

from apps.platform_core.models import Tenant


_current_tenant: ContextVar[
    Optional[Tenant]
] = ContextVar(
    "current_tenant",
    default=None,
)


class TenantContext:
    """
    Holds the tenant associated with the current execution context.
    """

    @classmethod
    def set(cls, tenant: Tenant):
        return _current_tenant.set(tenant)

    @classmethod
    def get(cls) -> Optional[Tenant]:
        return _current_tenant.get()

    @classmethod
    def require(cls) -> Tenant:
        tenant = cls.get()

        if tenant is None:
            raise RuntimeError(
                "No active EduVantage tenant context."
            )

        return tenant

    @classmethod
    def clear(cls, token=None):
        if token is not None:
            _current_tenant.reset(token)
        else:
            _current_tenant.set(None)