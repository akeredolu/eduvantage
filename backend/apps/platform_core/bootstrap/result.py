from dataclasses import dataclass, field


@dataclass(slots=True)
class BootstrapResult:
    """
    Result returned by every bootstrap task.
    """

    task_name: str
    success: bool
    message: str = ""
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    duration_ms: float = 0.0
