# apps/authentication/middleware/session_activity.py

from apps.authentication.repositories.session_repository import SessionRepository


class SessionActivityMiddleware:
    """
    Middleware that tracks and updates user activity timestamps on incoming requests.
    Execution runs post-response view handling for authenticated active sessions.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        user = getattr(request, "user", None)
        session = getattr(request, "session", None)
        session_key = getattr(session, "session_key", None)

        if user and user.is_authenticated and session_key:
            SessionRepository.update_activity(session_key=session_key)

        return response
