# apps/shared/events/base.py

from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class DomainEvent:
    """
    Base class for all domain events across the platform.
    """

    occurred_at: datetime
