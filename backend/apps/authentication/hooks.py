# apps/authentication/hooks.py

def on_login_success(
    *,
    request,
    user,
):
    """
    Fired when a user successfully logs in.
    """
    return


def on_login_failed(
    *,
    request,
    email,
):
    """
    Fired when a login attempt fails.
    """
    return


def on_logout(
    *,
    request,
    user,
):
    """
    Fired when a user logs out.
    """
    return


def on_password_changed(
    *,
    request,
    user,
):
    """
    Fired when a password
    has been changed or reset.
    """
    return


def on_email_verified(*, request, user):
    """
    Step 51: Fired after successful email verification.
    """
    return


def on_user_login(*, request, user, session):
    pass


def on_user_logout(*, request, user, session):
    pass


def on_session_created(*, session):
    """
    Step 74: Fired when a new UserSession record is saved.
    """
    pass


def on_session_expired(*, session):
    """
    Step 74: Fired when a session reaches expiration or is force-terminated.
    """
    pass


def on_new_device_detected(*, user, session):
    """
    Step 74: Fired when a login originates from an unrecognized device/IP combo.
    """
    pass


def on_multiple_sessions_detected(*, user, count):
    """
    Step 74: Fired when a user exceeds a threshold of concurrent active sessions.
    """
    pass


def on_suspicious_login_detected(*, user, ip_address, reason):
    """
    Step 74: Fired when anomalous session characteristics are detected.
    """
    pass

