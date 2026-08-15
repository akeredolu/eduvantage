import logging
import time

from apps.platform_core.bootstrap.result import BootstrapResult

logger = logging.getLogger(__name__)


class BootstrapPipeline:
    """
    Executes bootstrap tasks sequentially.
    """

    def __init__(
        self,
        tasks,
    ):
        self.tasks = tasks

    def execute(
        self,
        context,
    ):
        results = []

        for task in self.tasks:
            start_time = time.perf_counter()

            try:
                result = task.execute(context)
            except Exception as e:
                logger.exception(
                    f"Unhandled exception in task: {getattr(task, 'name', 'Unknown Task')}"
                )
                result = BootstrapResult(
                    task_name=getattr(task, "name", "Unknown Task"),
                    success=False,
                    message=f"Unhandled exception: {str(e)}",
                    errors=[str(e)],
                )

            # Record total duration in milliseconds
            result.duration_ms = (time.perf_counter() - start_time) * 1000.0

            results.append(result)

            if not result.success:
                break

        return results