# apps/authentication/utils/metadata.py

from typing import Any, Dict


def get_client_ip(request) -> str:
    """
    Extracts the client's IP address from request headers.
    Checks HTTP_X_FORWARDED_FOR first (for reverse proxies/load balancers).
    """
    if request is None:
        return ""

    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        ip = x_forwarded_for.split(",")[0].strip()
    else:
        ip = request.META.get("REMOTE_ADDR", "")
    return ip


def get_request_metadata(request) -> Dict[str, Any]:
    """
    Extracts standard context metadata from an incoming HTTP request.
    """
    if request is None:
        return {
            "ip_address": "",
            "user_agent": "",
        }

    user_agent = request.META.get("HTTP_USER_AGENT", "")
    ip_address = get_client_ip(request)

    return {
        "ip_address": ip_address,
        "user_agent": user_agent,
    }
