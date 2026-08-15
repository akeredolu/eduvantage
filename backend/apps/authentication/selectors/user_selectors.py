from typing import Optional
from apps.identity_core.models import User

def get_user_by_email(email: str) -> Optional[User]:
    """
    Return active, non-deleted user by email.
    """
    return (
        User.objects
        .filter(
            email__iexact=email,
            is_deleted=False,
        )
        .first()
    )
