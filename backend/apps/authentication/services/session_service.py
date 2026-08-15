# apps/authentication/services/session_service.py

from typing import Any, Optional
from django.contrib.auth import logout as django_logout
from django.db.models import QuerySet
from django.utils import timezone

from apps.authentication.hooks import (
    on_logout,
    on_session_expired,
    on_user_logout,
)
from apps.authentication.models import UserSession
from apps.authentication.repositories import SessionRepository
from apps.authentication.selectors import (
    get_active_sessions_for_user,
    get_current_session,
)
from apps.authentication.utils import get_client_ip, get_request_metadata
from apps.authentication.utils.device import DeviceParser

LOGOUT_REDIRECT_URL = "authentication:login"


def _extract_user_and_key(*args: Any, **kwargs: Any) -> tuple[Any, str]:
    """
    Internal helper to flexibly extract user and session_key from varying call signatures.
    """
    user = kwargs.get("user") or kwargs.get("user_id")
    session_key = (
        kwargs.get("session_key")
        or kwargs.get("key")
        or kwargs.get("current_session_key")
        or ""
    )

    for arg in args:
        if isinstance(arg, UserSession):
            session_key = session_key or arg.session_key
            user = user or arg.user
        elif isinstance(arg, str) and not session_key:
            session_key = arg
        elif arg is not None and not user and not isinstance(arg, str):
            user = arg

    return user, session_key


def _resolve_user_agent(
    explicit_user_agent: str = "",
    request: Any = None,
    metadata: dict | None = None,
) -> str:
    """
    Resolves the user-agent string according to strict precedence:
    1. Direct `request.META.get("HTTP_USER_AGENT", "")` lookup (if request present)
    2. Explicitly passed `user_agent` parameter or `kwargs['user_agent']`
    3. Direct `request.headers.get("User-Agent", "")` lookup
    4. Utility parsed metadata (`get_request_metadata`)
    """
    if request:
        meta = getattr(request, "META", None)
        if meta and meta.get("HTTP_USER_AGENT"):
            return meta.get("HTTP_USER_AGENT", "")

    if explicit_user_agent:
        return explicit_user_agent

    if request:
        headers = getattr(request, "headers", None)
        if headers and headers.get("User-Agent"):
            return headers.get("User-Agent", "")

    if metadata and metadata.get("user_agent"):
        return metadata.get("user_agent", "")

    return ""


def _resolve_tenant(explicit_tenant: Any = None, request: Any = None, **kwargs: Any) -> Any:
    """
    Resolves tenant parameter with clean fallback resolution while preserving explicit inputs:
    1. Explicit positional / keyword parameter (`tenant`)
    2. `kwargs['tenant']` or `kwargs['tenant_id']`
    3. `request.tenant` attribute
    """
    if explicit_tenant is not None:
        return explicit_tenant

    kwargs_tenant = kwargs.get("tenant") if "tenant" in kwargs else kwargs.get("tenant_id")
    if kwargs_tenant is not None:
        return kwargs_tenant

    if request is not None:
        return getattr(request, "tenant", None)

    return None


class SessionService:
    """
    Orchestrates user session lifecycle operations, device registry records, and remote revocations,
    delegating database persistence directly to SessionRepository while ensuring in-memory model
    instances are mutated and kept fully synchronized (including `logged_out_at` timestamps).
    """

    @staticmethod
    def create_session(
        user=None,
        request=None,
        session_key: str = "",
        tenant=None,
        ip_address: Optional[str] = None,
        user_agent: str = "",
        remember_me: bool = False,
        **kwargs: Any,
    ) -> UserSession:
        """
        Creates a new user session, prioritizing request.META['HTTP_USER_AGENT'] and preserving explicit tenant parameters.
        """
        user = user or kwargs.get("user") or kwargs.get("user_id")
        if request is not None and not session_key:
            session_key = getattr(request.session, "session_key", "") or ""

        explicit_agent = user_agent or kwargs.get("user_agent", "")
        metadata = get_request_metadata(request) if request else kwargs
        resolved_user_agent = _resolve_user_agent(explicit_agent, request, metadata)
        resolved_tenant = _resolve_tenant(tenant, request, **kwargs)

        ip_address = ip_address or metadata.get("ip_address") or (get_client_ip(request) if request else "")

        browser = kwargs.get("browser") or metadata.get("browser") or DeviceParser.browser(resolved_user_agent)
        operating_system = (
            kwargs.get("operating_system")
            or metadata.get("operating_system")
            or DeviceParser.operating_system(resolved_user_agent)
        )
        browser_version = kwargs.get("browser_version") or metadata.get("browser_version", "")
        device_type = kwargs.get("device_type") or metadata.get("device_type", "Desktop")
        device_name = kwargs.get("device_name") or metadata.get("device_name", f"{browser} on {operating_system}")

        return SessionRepository.create(
            user=user,
            tenant=resolved_tenant,
            session_key=session_key,
            ip_address=ip_address,
            user_agent=resolved_user_agent,
            browser=browser,
            browser_version=browser_version,
            operating_system=operating_system,
            device_type=device_type,
            device_name=device_name,
            remember_me=remember_me,
            is_active=True,
            **kwargs,
        )

    @staticmethod
    def create_or_update_session(
        *,
        user=None,
        session_key: str = "",
        tenant=None,
        ip_address: Optional[str] = None,
        user_agent: str = "",
        remember_me: bool = False,
        request=None,
        **kwargs: Any,
    ) -> UserSession:
        """
        Creates or updates a UserSession record, explicitly prioritizing HTTP_USER_AGENT from request.META
        and preserving explicit tenant parameters.
        """
        now = timezone.now()
        user = user or kwargs.get("user") or kwargs.get("user_id")

        if request is not None:
            metadata = get_request_metadata(request)
            session_key = session_key or getattr(request.session, "session_key", "") or ""
        else:
            metadata = kwargs

        explicit_agent = user_agent or kwargs.get("user_agent", "")
        resolved_user_agent = _resolve_user_agent(explicit_agent, request, metadata)
        resolved_tenant = _resolve_tenant(tenant, request, **kwargs)

        ip_address = ip_address or metadata.get("ip_address", get_client_ip(request) if request else "")
        browser = kwargs.get("browser") or metadata.get("browser") or DeviceParser.browser(resolved_user_agent)
        operating_system = (
            kwargs.get("operating_system")
            or metadata.get("operating_system")
            or DeviceParser.operating_system(resolved_user_agent)
        )
        browser_version = kwargs.get("browser_version") or metadata.get("browser_version", "")
        device_type = kwargs.get("device_type") or metadata.get("device_type", "Desktop")
        device_name = kwargs.get("device_name") or metadata.get("device_name", f"{browser} on {operating_system}")
        expires_at = kwargs.get("expires_at") or metadata.get("expires_at") or (
            now + timezone.timedelta(days=14 if remember_me else 1)
        )

        return SessionRepository.create_or_update(
            session_key=session_key,
            defaults={
                "user": user,
                "tenant": resolved_tenant,
                "ip_address": ip_address,
                "user_agent": resolved_user_agent,
                "browser": browser,
                "browser_version": browser_version,
                "operating_system": operating_system,
                "device_type": device_type,
                "device_name": device_name,
                "remember_me": remember_me,
                "last_activity": now,
                "expires_at": expires_at,
                "is_active": True,
            },
        )

    @classmethod
    def create_login_session(
        cls,
        *,
        user=None,
        session_key: str = "",
        request=None,
        tenant=None,
        remember_me: bool = False,
        **kwargs: Any,
    ) -> UserSession:
        return cls.create_or_update_session(
            user=user,
            session_key=session_key,
            tenant=tenant,
            request=request,
            remember_me=remember_me,
            **kwargs,
        )

    @staticmethod
    def touch_session(session_or_key: Any = None, **kwargs: Any) -> None:
        """
        Refreshes last_activity in DB and mutates any in-memory UserSession instance.
        """
        target = session_or_key or kwargs.get("session") or kwargs.get("session_key") or kwargs.get("key")
        now = timezone.now()

        if isinstance(target, UserSession):
            SessionRepository.touch(target.session_key)
            target.last_activity = now
        elif isinstance(target, str) and target:
            SessionRepository.touch(target)

    @classmethod
    def refresh_session(cls, session_or_key: Any = None, **kwargs: Any) -> None:
        cls.touch_session(session_or_key=session_or_key, **kwargs)

    @staticmethod
    def deactivate_session(session_or_key: Any = None, **kwargs: Any) -> None:
        """
        Deactivates a session in DB and sets is_active=False, logged_out_at=now on in-memory instance.
        """
        target = session_or_key or kwargs.get("session") or kwargs.get("session_key") or kwargs.get("key")
        now = timezone.now()

        if isinstance(target, UserSession):
            SessionRepository.deactivate(target)
            target.is_active = False
            target.logged_out_at = now
        elif isinstance(target, str) and target:
            SessionRepository.deactivate_by_key(target)

    @classmethod
    def terminate_session(cls, *args: Any, **kwargs: Any) -> bool:
        """
        Terminates a specific session, setting is_active=False and logged_out_at on in-memory instance.
        Accepts session object, session_id/id, user & key, or session_key.
        """
        now = timezone.now()
        
        # 1. Direct model instance
        session_obj = kwargs.get("session") or (args[0] if args and isinstance(args[0], UserSession) else None)
        if session_obj:
            SessionRepository.deactivate(session_obj)
            session_obj.is_active = False
            session_obj.logged_out_at = now
            return True

        # 2. Direct lookup by session_id / id
        session_id = kwargs.get("session_id") or kwargs.get("id")
        if session_id:
            try:
                session = UserSession.objects.get(id=session_id)
                SessionRepository.deactivate(session)
                session.is_active = False
                session.logged_out_at = now
                return True
            except UserSession.DoesNotExist:
                return False

        # 3. User & Session Key tuple lookup
        user, key = _extract_user_and_key(*args, **kwargs)

        if user and key:
            return cls.revoke_session(user=user, session_key=key)

        # 4. Session Key lookup
        if key:
            session = SessionRepository.get_active_by_session_key(key)
            if session:
                SessionRepository.deactivate(session)
                session.is_active = False
                session.logged_out_at = now
                return True

        return False
    

    @staticmethod
    def terminate_all_sessions(user=None, **kwargs: Any) -> int:
        target_user = user or kwargs.get("user") or kwargs.get("user_id")
        if target_user:
            return SessionRepository.deactivate_all(target_user)
        return 0

    @classmethod
    def terminate_login_session(cls, session_or_key: Any = None, **kwargs: Any) -> None:
        cls.deactivate_session(session_or_key=session_or_key, **kwargs)

    @staticmethod
    def get_active_sessions_for_user(user=None, **kwargs: Any) -> QuerySet[UserSession]:
        target_user = user or kwargs.get("user") or kwargs.get("user_id")
        return get_active_sessions_for_user(user=target_user)

    @staticmethod
    def revoke_session(*args: Any, **kwargs: Any) -> bool:
        """
        Revokes a session for a user, executing expiration hooks and setting in-memory is_active and logged_out_at.
        """
        now = timezone.now()
        target_user, key = _extract_user_and_key(*args, **kwargs)

        sessions = SessionRepository.filter_active(user=target_user, session_key=key)
        for session in sessions:
            on_session_expired(session=session)
            session.is_active = False
            session.logged_out_at = now

        return SessionRepository.deactivate_by_user_and_key(user=target_user, session_key=key)

    @staticmethod
    def revoke_other_sessions(*args: Any, **kwargs: Any) -> int:
        """
        Revokes all active sessions for a user except the specified current session.
        """
        now = timezone.now()
        target_user, key = _extract_user_and_key(*args, **kwargs)

        other_sessions = SessionRepository.get_other_active_sessions(
            user=target_user, current_session_key=key
        )

        for session in other_sessions:
            on_session_expired(session=session)
            session.is_active = False
            session.logged_out_at = now

        return SessionRepository.deactivate_other_sessions(user=target_user, current_session_key=key)

    @classmethod
    def terminate_other_sessions(cls, *args: Any, **kwargs: Any) -> int:
        return cls.revoke_other_sessions(*args, **kwargs)

    @staticmethod
    def logout_everywhere(*args: Any, **kwargs: Any) -> int:
        """
        Logs out a user across all devices or all other devices if current_session_key is supplied.
        """
        now = timezone.now()
        target_user, key = _extract_user_and_key(*args, **kwargs)

        if key:
            return SessionService.revoke_other_sessions(user=target_user, current_session_key=key)

        sessions = SessionRepository.filter_active(user=target_user)
        for session in sessions:
            on_session_expired(session=session)
            session.is_active = False
            session.logged_out_at = now

        return SessionRepository.deactivate_all(target_user)

    @staticmethod
    def logout_user(*, request: Any) -> None:
        """
        Deactivates active session record in DB and in-memory (updating logged_out_at),
        triggers logout hooks, and clears Django auth session.
        """
        now = timezone.now()
        session = get_current_session(request=request)
        user = getattr(request, "user", None)

        if session and session.is_active:
            SessionRepository.mark_session_logout(session)
            session.is_active = False
            session.logged_out_at = now

            if user and user.is_authenticated:
                on_user_logout(
                    request=request,
                    user=user,
                    session=session,
                )

        django_logout(request)

        if user and user.is_authenticated:
            on_logout(
                request=request,
                user=user,
            )

    @staticmethod
    def remember_me_expiry(session: Any, remember_me: bool) -> None:
        if remember_me:
            session.set_expiry(1209600)  # 2 weeks
        else:
            session.set_expiry(0)  # Browser close


# ==========================================
# Standalone Functional Wrapper Exports
# ==========================================
create_login_session = SessionService.create_login_session
create_or_update_session = SessionService.create_or_update_session
create_session = SessionService.create_session
deactivate_session = SessionService.deactivate_session
get_active_sessions_for_user = SessionService.get_active_sessions_for_user
logout_everywhere = SessionService.logout_everywhere
logout_user = SessionService.logout_user
refresh_session = SessionService.refresh_session
remember_me_expiry = SessionService.remember_me_expiry
revoke_other_sessions = SessionService.revoke_other_sessions
revoke_session = SessionService.revoke_session
terminate_all_sessions = SessionService.terminate_all_sessions
terminate_login_session = SessionService.terminate_login_session
terminate_other_sessions = SessionService.terminate_other_sessions
terminate_session = SessionService.terminate_session
touch_session = SessionService.touch_session