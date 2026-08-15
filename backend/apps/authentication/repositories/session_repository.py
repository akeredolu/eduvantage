# apps/authentication/repositories/session_repository.py

from datetime import timedelta
from django.utils import timezone
from apps.authentication.models import UserSession


class SessionRepository:

    @staticmethod
    def create(**kwargs):
        return UserSession.objects.create(**kwargs)

    @staticmethod
    def get_active_by_session_key(session_key):
        return (
            UserSession.objects
            .filter(session_key=session_key, is_active=True)
            .first()
        )

    @staticmethod
    def active_for_user(user=None, tenant=None, **kwargs):
        filters = {"is_active": True}
        
        target_user = user or kwargs.get("user")
        if target_user:
            filters["user"] = target_user

        target_tenant = tenant or kwargs.get("tenant")
        if target_tenant is not None:
            filters["tenant"] = target_tenant
        elif "tenant_id" in kwargs:
            filters["tenant_id"] = kwargs["tenant_id"]

        # Pass along any extra specific filters
        for key, value in kwargs.items():
            if key not in ("user", "tenant", "tenant_id"):
                filters[key] = value

        return UserSession.objects.filter(**filters)

    @staticmethod
    def filter_active(**kwargs):
        return UserSession.objects.filter(is_active=True, **kwargs)

    @staticmethod
    def get_other_active_sessions(user, current_session_key):
        return (
            UserSession.objects
            .filter(user=user, is_active=True)
            .exclude(session_key=current_session_key)
        )

    @staticmethod
    def deactivate(session):
        now = timezone.now()
        session.is_active = False
        if hasattr(session, "logged_out_at"):
            session.logged_out_at = now
            session.save(update_fields=["is_active", "logged_out_at"])
        else:
            session.save(update_fields=["is_active"])
        return session

    @staticmethod
    def deactivate_other_sessions(user, current_session_key):
        now = timezone.now()
        qs = SessionRepository.get_other_active_sessions(user, current_session_key)
        count = qs.count()
        qs.update(is_active=False, logged_out_at=now)
        return count

    @staticmethod
    def touch(session_key_or_instance):
        now = timezone.now()
        if isinstance(session_key_or_instance, UserSession):
            session_key_or_instance.last_activity = now
            session_key_or_instance.save(update_fields=["last_activity"])
            return session_key_or_instance
        
        session = UserSession.objects.filter(session_key=session_key_or_instance).first()
        if session:
            session.last_activity = now
            session.save(update_fields=["last_activity"])
            return session
        return None

    @staticmethod
    def mark_session_logout(session):
        return SessionRepository.deactivate(session)

    @staticmethod
    def deactivate_all(user):
        now = timezone.now()
        return (
            UserSession.objects
            .filter(user=user, is_active=True)
            .update(is_active=False, logged_out_at=now)
        )

    @staticmethod
    def update_activity(session_key: str) -> None:
        """
        Updates last_activity timestamp for an active session.
        Throttled: execution skipped if last update was under 60 seconds ago.
        """
        if not session_key:
            return

        session = (
            UserSession.objects.filter(
                session_key=session_key,
                is_active=True,
            )
            .only("id", "last_activity")
            .first()
        )

        if not session:
            return

        now = timezone.now()

        if session.last_activity and (now - session.last_activity) < timedelta(seconds=60):
            return

        session.last_activity = now
        session.save(update_fields=["last_activity"])