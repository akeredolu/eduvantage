# apps/authentication/listeners.py

import logging
from apps.audit.services import AuditService
from apps.authentication.events import UserLoggedIn
from apps.identity_core.models import User
from apps.platform_core.models import Tenant
from apps.shared.events import EventDispatcher

logger = logging.getLogger(__name__)


def handle_user_login(event: UserLoggedIn) -> None:
    """
    Listener callback for UserLoggedIn event.
    Records structured audit entry via the platform AuditService.
    """
    user = User.objects.filter(id=event.user_id).first()
    tenant = Tenant.objects.filter(id=event.tenant_id).first() if event.tenant_id else None

    AuditService.log(
        tenant=tenant,
        user=user,
        action="LOGIN",
        resource="AUTHENTICATION",
        object_id=str(user.id) if user else "",
        metadata={
            "session_key": event.session_key,
        },
    )


def register_authentication_listeners() -> None:
    """
    Registers all authentication domain listeners.
    """
    EventDispatcher.register(UserLoggedIn, handle_user_login)