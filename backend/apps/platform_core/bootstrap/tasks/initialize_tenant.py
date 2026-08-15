from apps.platform_core.bootstrap import (
    BootstrapResult,
)

from .base_task import BootstrapTask


class InitializeTenantTask(
    BootstrapTask,
):

    name = "Initialize Tenant"

    def execute(
        self,
        context,
    ):

        return BootstrapResult(
            task_name=self.name,
            success=True,
            message="Bootstrap framework operational.",
        )