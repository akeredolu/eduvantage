from dataclasses import dataclass, field
from typing import Any


@dataclass
class Result:
    """
    Standard return object for application services.
    """

    success: bool
    message: str = ""

    payload: Any = None

    errors: list[str] = field(default_factory=list)

    warnings: list[str] = field(default_factory=list)
