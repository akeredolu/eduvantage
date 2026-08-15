from django.conf import settings
from django.core import signing
from django.core.exceptions import ValidationError


class TokenService:
    """
    Generates and validates signed tokens.
    """

    SALT = "authentication"

    @classmethod
    def generate(
        cls,
        payload,
    ):
        signer = signing.TimestampSigner(
            salt=cls.SALT,
        )

        return signer.sign_object(
            payload,
        )

    @classmethod
    def verify(
        cls,
        token,
        max_age=3600,
    ):
        signer = signing.TimestampSigner(
            salt=cls.SALT,
        )

        return signer.unsign_object(
            token,
            max_age=max_age,
        )


class PasswordResetToken:
    """
    Specialized token handler for password reset workflows.
    """

    PURPOSE = "password_reset"
    MAX_AGE = 3600  # 1 hour

    @classmethod
    def generate(
        cls,
        user,
    ):
        payload = {
            "user_id": str(user.id),
            "purpose": cls.PURPOSE,
        }

        return TokenService.generate(
            payload=payload,
        )

    @classmethod
    def verify(
        cls,
        token,
        max_age=MAX_AGE,
    ):
        try:
            payload = TokenService.verify(
                token=token,
                max_age=max_age,
            )
        except (signing.BadSignature, signing.SignatureExpired):
            raise ValidationError(
                "Invalid token."
            )

        if not isinstance(payload, dict) or payload.get("purpose") != cls.PURPOSE:
            raise ValidationError(
                "Invalid token."
            )

        return payload
    
    
class EmailVerificationToken:
    """
    Specialized token handler for email verification workflows.
    """

    PURPOSE = "verify_email"
    MAX_AGE = 86400  # 24 hours

    @classmethod
    def generate(
        cls,
        user,
    ):
        payload = {
            "user_id": str(user.id),
            "purpose": cls.PURPOSE,
        }

        return TokenService.generate(
            payload=payload,
        )

    @classmethod
    def verify(
        cls,
        token,
        max_age=MAX_AGE,
    ):
        try:
            payload = TokenService.verify(
                token=token,
                max_age=max_age,
            )
        except (signing.BadSignature, signing.SignatureExpired):
            raise ValidationError(
                "Invalid or expired verification link."
            )

        if not isinstance(payload, dict) or payload.get("purpose") != cls.PURPOSE:
            raise ValidationError(
                "Invalid or expired verification link."
            )

        return payload