# apps/notifications/listeners.py

from apps.notifications.services import NotificationService


class AuthenticationNotificationListener:
    """
    Listens for decoupled authentication domain events and dispatches notifications.
    """

    @staticmethod
    def handle_user_registered(event):
        payload = getattr(event, "payload", {}) if hasattr(event, "payload") else event
        email = payload.get("email") if isinstance(payload, dict) else getattr(event, "email", None)
        if email:
            NotificationService.send_email(
                recipient=email,
                subject="Welcome to EduVantage",
                template_name="notifications/authentication/welcome.html",
                context={"email": email},
            )

    @staticmethod
    def handle_account_locked(event):
        payload = getattr(event, "payload", {}) if hasattr(event, "payload") else event
        email = payload.get("email") if isinstance(payload, dict) else getattr(event, "email", None)
        if email:
            NotificationService.send_email(
                recipient=email,
                subject="Security Alert: Account Locked",
                template_name="notifications/authentication/account_locked.html",
                context={"email": email},
            )

    @staticmethod
    def handle_password_reset_requested(event):
        payload = getattr(event, "payload", {}) if hasattr(event, "payload") else event
        email = payload.get("email") if isinstance(payload, dict) else getattr(event, "email", None)
        reset_link = payload.get("reset_link", "") if isinstance(payload, dict) else getattr(event, "reset_link", "")
        if email:
            NotificationService.send_email(
                recipient=email,
                subject="Reset Your Password",
                template_name="notifications/authentication/password_reset.html",
                context={
                    "email": email,
                    "reset_link": reset_link,
                },
            )


def register_notification_listeners():
    """
    Registers notification handlers dynamically with the platform EventDispatcher.
    """
    from apps.shared.events import EventDispatcher

    handlers = [
        ("USER_REGISTERED", AuthenticationNotificationListener.handle_user_registered),
        ("ACCOUNT_LOCKED", AuthenticationNotificationListener.handle_account_locked),
        ("PASSWORD_RESET_REQUESTED", AuthenticationNotificationListener.handle_password_reset_requested),
    ]

    for event_name, handler in handlers:
        if hasattr(EventDispatcher, "register"):
            EventDispatcher.register(event_name, handler)
        elif hasattr(EventDispatcher, "subscribe"):
            EventDispatcher.subscribe(event_name, handler)
        elif hasattr(EventDispatcher, "connect"):
            EventDispatcher.connect(event_name, handler)
