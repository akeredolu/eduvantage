from contextlib import contextmanager

from apps.platform_core.infrastructure.schema_manager import (
    SchemaManager,
)
from apps.platform_core.models import Tenant


class TenantDatabaseContext:
    """
    Safely activates a tenant PostgreSQL schema for a block of work.

    The schema is always restored when the context exits.
    """

    @classmethod
    @contextmanager
    def activate(cls, tenant: Tenant):
        """
        Temporarily activate the supplied tenant schema.
        """

        SchemaManager.activate_for_tenant(
            tenant
        )

        try:
            yield tenant

        finally:
            SchemaManager.reset()
