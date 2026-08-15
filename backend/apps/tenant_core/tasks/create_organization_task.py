import time

from apps.platform_core.bootstrap.tasks.base_task import BootstrapTask
from apps.platform_core.bootstrap.result import BootstrapResult
from apps.platform_core.infrastructure.tenant_database_context import (
    TenantDatabaseContext,
)
from apps.tenant_core.services import OrganizationService


class CreateOrganizationTask(BootstrapTask):

    name = "Create Organization"

    def execute(self, context) -> BootstrapResult:

        started = time.perf_counter()
        tenant = context.tenant

        # Crucial: Activate the tenant context so Django's search path points to the tenant's schema
        with TenantDatabaseContext.activate(tenant):
            OrganizationService().create(
                code="ORG-000001",
                name=tenant.name,
                legal_name=tenant.name,
                short_name=tenant.name,
            )

        duration = (time.perf_counter() - started) * 1000

        return BootstrapResult(
            task_name=self.name,
            success=True,
            message="Organization created.",
            duration_ms=duration,
        )