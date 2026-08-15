from typing import Optional
from django.db.models import QuerySet
from apps.authentication.models import UserSession

class SessionSelector:
    """
    Service class encapsulating database query operations for UserSession records.
    """

    @staticmethod
    def active_sessions(user) -> QuerySet[UserSession]:
        return (
            UserSession.objects
            .filter(user=user, is_active=True)
            .order_by("-last_activity")
        )

    @staticmethod
    def current_session(session_key: str) -> Optional[UserSession]:
        if not session_key:
            return None
        return UserSession.objects.filter(session_key=session_key, is_active=True).first()

    @staticmethod
    def get_session_by_key(session_key: str) -> Optional[UserSession]:
        if not session_key:
            return None
        return UserSession.objects.filter(session_key=session_key).first()

    @classmethod
    def get_active_sessions(cls, user) -> QuerySet[UserSession]:
        return cls.active_sessions(user=user)

    @classmethod
    def get_active_sessions_for_user(cls, *, user) -> QuerySet[UserSession]:
        return cls.active_sessions(user=user)

    @staticmethod
    def get_all_sessions_for_user(user=None, *, user_id=None) -> QuerySet[UserSession]:
        target_user = user or user_id
        if not target_user:
            return UserSession.objects.none()
        return UserSession.objects.filter(user=target_user)

    @classmethod
    def get_current_session(cls, user=None, request=None) -> Optional[UserSession]:
        if request is not None:
            session_key = getattr(request.session, "session_key", None)
            if session_key:
                session = cls.get_session_by_key(session_key=session_key)
                if session:
                    return session
            user = user or getattr(request, "user", None)

        if user and user.is_authenticated:
            return UserSession.objects.filter(
                user=user,
                is_current=True,
                is_active=True,
            ).first()

        return None

    @classmethod
    def get_current_session_by_request(cls, *, request) -> Optional[UserSession]:
        session_key = getattr(request.session, "session_key", None)
        return cls.get_session_by_key(session_key=session_key)

    @staticmethod
    def get_active_tenant_sessions(tenant) -> QuerySet[UserSession]:
        return UserSession.objects.active().filter(tenant=tenant)

    @classmethod
    def get_active_sessions_for_tenant(cls, *, tenant) -> QuerySet[UserSession]:
        return cls.get_active_tenant_sessions(tenant)

    @staticmethod
    def get_tenant_sessions(*, tenant) -> QuerySet[UserSession]:
        return UserSession.objects.for_tenant(tenant)

    @staticmethod
    def get_expired_sessions() -> QuerySet[UserSession]:
        return UserSession.objects.expired()

    @classmethod
    def get_other_active_sessions(cls, *, user, current_session_key: str) -> QuerySet[UserSession]:
        return cls.active_sessions(user=user).exclude(session_key=current_session_key)


def current_membership(request):
    return getattr(request.context, "membership", None)


def current_role(request):
    return getattr(request.context, "role", None)


def current_tenant(request):
    return getattr(request.context, "tenant", None)
