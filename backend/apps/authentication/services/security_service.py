# apps/authentication/services/security_service.py

from django.core.cache import cache
from apps.notifications.services import NotificationService


class SecurityService:
    MAX_ATTEMPTS = 5
    LOCKOUT_TIME = 900  # 15 minutes in seconds

    @classmethod
    def _get_cache_key(cls, identifier):
        email_or_user = getattr(identifier, "email", str(identifier))
        return f"failed_login_attempts:{email_or_user.lower()}"

    @classmethod
    def attempts(cls, identifier):
        """Returns the current number of failed login attempts."""
        key = cls._get_cache_key(identifier)
        return cache.get(key, 0)

    @classmethod
    def is_locked(cls, identifier):
        """Checks whether the account/IP is locked due to excess attempts."""
        return cls.attempts(identifier) >= cls.MAX_ATTEMPTS

    @classmethod
    def register_failure(cls, identifier):
        """Increments failed login counter in cache and returns new count."""
        key = cls._get_cache_key(identifier)
        current = cache.get(key, 0) + 1
        cache.set(key, current, timeout=cls.LOCKOUT_TIME)
        return current

    @classmethod
    def reset_attempts(cls, identifier):
        """Clears failed login counter on successful login."""
        key = cls._get_cache_key(identifier)
        cache.delete(key)

    # Alias clear to reset_attempts for compatibility
    clear = reset_attempts

    @classmethod
    def record_failed_login(cls, user=None, email=None, request=None, **kwargs):
        """
        Records a failed login attempt, supporting user, email, or request kwargs.
        Sends notification if appropriate.
        """
        target_email = email or (user.email if user else None)
        if target_email:
            cls.register_failure(target_email)

        if user and hasattr(user, "email"):
            try:
                NotificationService.send_email(
                    recipient=user.email,
                    subject="Security Alert: Failed Login Attempt",
                    template_name="authentication/email/security_alert.html",
                    context={"user": user},
                )
            except Exception:
                pass

        return True