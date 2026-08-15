# apps/authentication/events.py

from dataclasses import dataclass
from apps.shared.events.base import DomainEvent


@dataclass(slots=True)
class UserLoggedIn(DomainEvent):
    """
    Dispatched when a user successfully authenticates and establishes a session.
    """

    user_id: str
    tenant_id: str | None
    session_key: str


@dataclass(slots=True)
class UserLoggedOut(DomainEvent):
    """
    Dispatched when a user explicitly terminates their session.
    """

    user_id: str
    tenant_id: str | None
    session_key: str


@dataclass(slots=True)
class PasswordResetRequested(DomainEvent):
    """
    Dispatched when a password reset email token is generated.
    """

    user_id: str
    email: str


@dataclass(slots=True)
class PasswordResetCompleted(DomainEvent):
    """
    Dispatched after a user successfully updates their password via reset token.
    """

    user_id: str


@dataclass(slots=True)
class FailedLoginAttempt(DomainEvent):
    """
    Dispatched when authentication fails for security tracking and account locking.
    """

    email: str
    tenant_id: str | None
    ip_address: str | None
