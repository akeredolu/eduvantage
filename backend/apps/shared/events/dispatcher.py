# apps/shared/events/dispatcher.py

from typing import Callable, Type
from .base import DomainEvent


class EventDispatcher:
    """
    In-memory event dispatcher for decoupling cross-domain event listeners.
    """

    _listeners: dict[Type[DomainEvent], list[Callable]] = {}

    @classmethod
    def register(
        cls,
        event_type: Type[DomainEvent],
        listener: Callable,
    ) -> None:
        """
        Register a listener callback for a specific domain event type.
        """
        cls._listeners.setdefault(
            event_type,
            [],
        ).append(listener)

    @classmethod
    def dispatch(
        cls,
        event: DomainEvent,
    ) -> None:
        """
        Dispatch a domain event to all registered listeners.
        """
        listeners = cls._listeners.get(
            type(event),
            [],
        )

        for listener in listeners:
            listener(event)

    @classmethod
    def clear_listeners(cls) -> None:
        """
        Clear all registered listeners. Useful for unit testing isolation.
        """
        cls._listeners.clear()
