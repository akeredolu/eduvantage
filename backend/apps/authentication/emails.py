"""
Authentication email service helpers.

Views and services should call these functions instead of sending emails directly.
"""

import logging

from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)


def send_password_reset_email(
    *,
    user,
    token,
):
    """
    Send password reset email.
    """
    site_url = getattr(settings, "SITE_URL", "http://localhost:8000")
    reset_url = f"{site_url}/auth/reset-password/{token}/"

    try:
        send_mail(
            subject="Reset your password",
            message=f"Click here to reset your password: {reset_url}",
            from_email=getattr(settings, "DEFAULT_FROM_EMAIL", "webmaster@localhost"),
            recipient_list=[user.email],
            fail_silently=False,
        )
    except Exception as exc:
        logger.error("Failed to send password reset email to %s: %s", user.email, exc)


def send_email_verification(
    *,
    user,
    token,
):
    """
    Send email verification link to user.
    """
    site_url = getattr(settings, "SITE_URL", "http://localhost:8000")
    verify_url = f"{site_url}/auth/verify-email/{token}/"

    try:
        send_mail(
            subject="Verify your email address",
            message=f"Click here to verify your email: {verify_url}",
            from_email=getattr(settings, "DEFAULT_FROM_EMAIL", "webmaster@localhost"),
            recipient_list=[user.email],
            fail_silently=False,
        )
    except Exception as exc:
        logger.error("Failed to send verification email to %s: %s", user.email, exc)


def send_magic_login_email(
    *,
    user,
    token,
):
    """
    Send magic login link email.
    """
    pass


def send_invitation_email(
    *,
    email,
    token,
    invited_by=None,
):
    """
    Send tenant or platform invitation email.
    """
    pass