from apps.platform_core.models import Tenant
from apps.platform_core.repositories.tenant_repository import (
    TenantRepository,
)


class TenantResolutionError(Exception):
    """Raised when a tenant cannot be resolved."""


class TenantResolver:
    """
    Application service responsible for resolving tenants.
    """

    @staticmethod
    def by_slug(slug: str) -> Tenant:
        tenant = TenantRepository.get_active_by_slug(
            slug
        )

        if tenant is None:
            raise TenantResolutionError(
                f"Active tenant not found: {slug}"
            )

        return tenant
