# apps/authentication/services/login_service.py

from django.contrib.auth import authenticate, login, get_user_model
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.authentication.events import UserLoggedIn
from apps.authentication.services.security_service import SecurityService
from apps.shared.events import EventDispatcher

from .audit_service import (
    log_login_failure,
    log_login_success,
)

User = get_user_model()

# Configuration Settings
SESSION_BROWSER = 0
SESSION_REMEMBER_ME = 60 * 60 * 24 * 30  # 30 days in seconds

MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_MINUTES = 15

LOGIN_REDIRECT_URL = "/"


def check_login_throttle(
    *,
    request,
    email,
):
    """
    Hook for rate limiting & account lockout checks via SecurityService.
    """
    clean_email = (email or "").strip().lower()

    if SecurityService.is_locked(clean_email):
        raise ValidationError("Too many failed login attempts.")


def authenticate_user(
    *,
    request,
    email,
    password,
):
    """
    Authenticate a user via credentials while tracking security failures.
    """
    clean_email = (email or "").strip().lower()

    # 1. Pre-check if account exists but is marked inactive.
    # Django's ModelBackend returns None for inactive users during authenticate(),
    # so we explicitly intercept inactive accounts to return the specific validation message.
    existing_user = User.objects.filter(email=clean_email).first()
    if existing_user and not existing_user.is_active:
        raise ValidationError("This account is inactive.")

    # 2. Perform standard Django authentication
    user = authenticate(
        request=request,
        email=clean_email,
        password=password,
    )

    if user is None:
        current_attempts = SecurityService.register_failure(clean_email)

        log_login_failure(
            request=request,
            email=clean_email,
        )

        # Triggers the exact string match expected by lockout tests
        if current_attempts >= MAX_LOGIN_ATTEMPTS:
            raise ValidationError("Too many failed login attempts.")

        raise ValidationError("Invalid email or password.")

    return user


def validate_login_context(
    *,
    request,
    user,
):
    """
    Validate account status, email verification, 
    and general security rules prior to establishing session.
    """
    if not user.is_active:
        raise ValidationError("This account is inactive.")

    if hasattr(user, "is_email_verified") and not user.is_email_verified:
        raise ValidationError("Please verify your email.")


def login_user(request, user, remember_me=False, tenant=None, **kwargs):
    """
    Log a user into the system, set session expiry, record audit logs,
    and dispatch domain events.
    """
    # 1. Clear lockout counter on successful authentication
    if hasattr(user, "email") and user.email:
        clean_email = user.email.strip().lower()
        if hasattr(SecurityService, "clear_attempts"):
            SecurityService.clear_attempts(clean_email)
        else:
            SecurityService.clear(clean_email)

    # 2. Standard Django authentication & session key creation
    login(request, user)

    # 3. Set session expiry based on remember_me flag
    if remember_me:
        request.session.set_expiry(SESSION_REMEMBER_ME)
    else:
        request.session.set_expiry(SESSION_BROWSER)

    # 4. Ensure the session key is saved before creating UserSession tracking
    if not request.session.session_key:
        request.session.save()

    # 5. Record UserSession tracking/audit trail
    log_login_success(
        request=request,
        user=user,
    )

    # 6. Dispatch decoupled domain event
    EventDispatcher.dispatch(
        UserLoggedIn(
            occurred_at=timezone.now(),
            user_id=str(user.id),
            tenant_id=str(tenant.id) if tenant else None,
            session_key=request.session.session_key or "",
        )
    )


def log_in_user(request, user, tenant=None, remember_me=False):
    """
    Establishes user session and dispatches domain event.
    """
    return login_user(
        request=request,
        user=user,
        remember_me=remember_me,
        tenant=tenant,
    )


def process_login(
    *,
    request,
    email,
    password,
    remember_me=False,
    tenant=None,
):
    """
    Orchestrate full authentication and login flow.
    """
    check_login_throttle(
        request=request,
        email=email,
    )

    user = authenticate_user(
        request=request,
        email=email,
        password=password,
    )

    validate_login_context(
        request=request,
        user=user,
    )

    login_user(
        request=request,
        user=user,
        remember_me=remember_me,
        tenant=tenant,
    )

    return user


class LoginService:
    """
    Class interface to orchestrate authentication workflows and provide backward
    compatibility for class-based imports in test suites and APIs.
    """

    @classmethod
    def login(cls, *, request, email, password, remember_me=False, tenant=None):
        user = process_login(
            request=request,
            email=email,
            password=password,
            remember_me=remember_me,
            tenant=tenant,
        )
        session_key = getattr(getattr(request, "session", None), "session_key", None)
        return user, session_key

    @staticmethod
    def process_login(*args, **kwargs):
        return process_login(*args, **kwargs)

    @staticmethod
    def authenticate_user(*args, **kwargs):
        return authenticate_user(*args, **kwargs)

    @staticmethod
    def validate_login_context(*args, **kwargs):
        return validate_login_context(*args, **kwargs)

    @staticmethod
    def login_user(*args, **kwargs):
        return login_user(*args, **kwargs)