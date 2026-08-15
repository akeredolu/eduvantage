# apps/authentication/utils/request.py

from django.http import HttpRequest


def get_client_ip(request: HttpRequest) -> str | None:
    """
    Extracts client IP address from HTTP headers or remote address.
    """
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        ip = x_forwarded_for.split(",")[0].strip()
    else:
        ip = request.META.get("REMOTE_ADDR")
    return ip


def get_request_metadata(request: HttpRequest) -> dict:
    """
    Extracts IP address and user-agent string from an incoming HTTP request.
    """
    return {
        "ip_address": get_client_ip(request),
        "user_agent": request.META.get("HTTP_USER_AGENT", ""),
    }
