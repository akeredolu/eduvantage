from abc import ABC, abstractmethod

from apps.platform_core.bootstrap.result import BootstrapResult


class BootstrapTask(ABC):
    """
    Base class for every bootstrap task.
    """

    name = "Unnamed Task"

    @abstractmethod
    def execute(
        self,
        context,
    ) -> BootstrapResult:
        """
        Execute the task.
        """
        raise NotImplementedError
