from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.identity_core.models import User

from apps.authentication.emails import (
    send_email_verification,
    send_password_reset_email,
)
from apps.authentication.selectors import get_user_by_email
from .session_service import logout_everywhere
from apps.authentication.tokens import EmailVerificationToken, PasswordResetToken


def request_password_reset(
    *,
    email,
):
    """
    Orchestrate password reset request.
    """
    user = get_user_by_email(email)

    if not user:
        return

    token = PasswordResetToken.generate(
        user=user,
    )

    send_password_reset_email(
        user=user,
        token=token,
    )


def reset_password(
    *,
    token,
    password,
):
    """
    Verify token, validate complexity, set new password, and revoke existing sessions.
    """
    payload = PasswordResetToken.verify(token)

    try:
        user = User.objects.get(
            id=payload["user_id"],
        )
    except (User.DoesNotExist, KeyError):
        raise ValidationError(
            "The password reset link is invalid or has expired."
        )

    validate_password(
        password,
        user=user,
    )

    user.set_password(password)

    user.save(
        update_fields=[
            "password",
        ]
    )

    logout_everywhere(
        user=user,
    )

    return user


def request_email_verification(
    *,
    user,
):
    """
    Generates a token and triggers sending verification email.
    """
    if user.is_email_verified:
        return

    token = EmailVerificationToken.generate(
        user=user,
    )

    send_email_verification(
        user=user,
        token=token,
    )


def verify_email(
    *,
    token,
):
    """
    Validates token signature/purpose and idempotently updates user state.
    """
    payload = EmailVerificationToken.verify(token)

    try:
        user = User.objects.get(
            id=payload["user_id"],
        )
    except (User.DoesNotExist, KeyError):
        raise ValidationError("Invalid or expired verification link.")

    if not user.is_email_verified:
        user.is_email_verified = True
        user.email_verified_at = timezone.now()

        user.save(
            update_fields=[
                "is_email_verified",
                "email_verified_at",
            ]
        )

    return user


def resend_verification_email(
    *,
    email,
):
    """
    Resend verification email to user.
    Maintains security by staying silent if the email doesn't exist or is already verified.
    """
    user = get_user_by_email(
        email,
    )

    if not user:
        return

    if user.is_email_verified:
        return

    request_email_verification(
        user=user,
    )
