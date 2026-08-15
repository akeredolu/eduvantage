# apps/shared/events/__init__.py

from .base import DomainEvent
from .dispatcher import EventDispatcher

__all__ = [
    "DomainEvent",
    "EventDispatcher",
]
