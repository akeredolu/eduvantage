import logging

logger = logging.getLogger(__name__)


def log_login_success(
    *,
    user,
    request,
):
    """
    Log successful user authentication event.
    """
    logger.info(
        "User %s logged in successfully.",
        user.email,
    )


def log_login_failure(
    *,
    email,
    request,
):
    """
    Log failed authentication attempt.
    """
    logger.warning(
        "Failed login attempt for %s",
        email,
    )


def log_logout(
    *,
    user,
    request,
):
    """
    Log user session logout event.
    """
    logger.info(
        "User %s logged out.",
        user.email,
    )