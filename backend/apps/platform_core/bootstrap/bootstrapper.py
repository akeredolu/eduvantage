from apps.platform_core.bootstrap.context import BootstrapContext
from apps.platform_core.bootstrap.pipeline import BootstrapPipeline
from apps.platform_core.bootstrap.tasks import InitializeTenantTask
from apps.tenant_core.tasks import CreateOrganizationTask


class TenantBootstrapper:
    """
    Engine responsible for executing tenant bootstrap operations.
    Encapsulates its default pipeline so callers don't need to know individual tasks.
    """

    def __init__(self):
        self.pipeline = BootstrapPipeline(
            tasks=[
                InitializeTenantTask(),
                CreateOrganizationTask(),
            ]
        )

    def bootstrap(self, tenant):
        """
        Builds context and executes the underlying task pipeline.
        """
        context = BootstrapContext(
            tenant=tenant,
        )

        return self.pipeline.execute(context)