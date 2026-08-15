# apps/authentication/services/__init__.py

from django.conf import settings

from .authorization_service import AuthorizationService
from .login_service import (
    LoginService,
    authenticate_user,
    check_login_throttle,
    login_user,
    process_login,
    validate_login_context,
)
from .password_service import (
    request_email_verification,
    request_password_reset,
    resend_verification_email,
    reset_password,
    verify_email,
)
from .security_service import SecurityService
from .session_service import (
    SessionService,
    create_login_session,
    create_session,
    logout_everywhere,
    logout_user,
    refresh_session,
    remember_me_expiry,
    terminate_login_session,
    terminate_other_sessions,
    terminate_session,
)
from .tenant_authentication_service import TenantAuthenticationService

# Export settings safely via services if views still import them from here
LOGIN_REDIRECT_URL = getattr(settings, "LOGIN_REDIRECT_URL", "/")
LOGOUT_REDIRECT_URL = getattr(settings, "LOGOUT_REDIRECT_URL", "/")

__all__ = [
    # Redirect URLs
    "LOGIN_REDIRECT_URL",
    "LOGOUT_REDIRECT_URL",
    # Class Services
    "AuthorizationService",
    "LoginService",
    "SecurityService",
    "SessionService",
    "TenantAuthenticationService",
    # Login Services
    "authenticate_user",
    "check_login_throttle",
    "login_user",
    "process_login",
    "validate_login_context",
    # Password & Email Verification Services
    "request_email_verification",
    "request_password_reset",
    "resend_verification_email",
    "reset_password",
    "verify_email",
    # Session Services
    "create_login_session",
    "create_session",
    "logout_everywhere",
    "logout_user",
    "refresh_session",
    "remember_me_expiry",
    "terminate_login_session",
    "terminate_other_sessions",
    "terminate_session",
]