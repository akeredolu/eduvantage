# apps/authentication/selectors/__init__.py

from .user_selectors import get_user_by_email
from .session_metrics_selectors import SessionMetricsSelector
from .session_selectors import (
    SessionSelector,
    current_membership,
    current_role,
    current_tenant,
)

# Function aliases for backwards compatibility across services
get_realtime_presence_metrics = SessionMetricsSelector.get_realtime_presence_metrics
get_session_by_key = SessionSelector.get_session_by_key
get_active_sessions = SessionSelector.get_active_sessions
get_active_sessions_for_user = SessionSelector.get_active_sessions_for_user
get_all_sessions_for_user = SessionSelector.get_all_sessions_for_user
get_current_session = SessionSelector.get_current_session
get_current_session_by_request = SessionSelector.get_current_session_by_request
get_active_tenant_sessions = SessionSelector.get_active_tenant_sessions
get_active_sessions_for_tenant = SessionSelector.get_active_sessions_for_tenant
get_tenant_sessions = SessionSelector.get_tenant_sessions
get_expired_sessions = SessionSelector.get_expired_sessions
get_other_active_sessions = SessionSelector.get_other_active_sessions

__all__ = [
    "get_user_by_email",
    "SessionMetricsSelector",
    "SessionSelector",
    "current_membership",
    "current_role",
    "current_tenant",
    "get_realtime_presence_metrics",
    "get_session_by_key",
    "get_active_sessions",
    "get_active_sessions_for_user",
    "get_all_sessions_for_user",
    "get_current_session",
    "get_current_session_by_request",
    "get_active_tenant_sessions",
    "get_active_sessions_for_tenant",
    "get_tenant_sessions",
    "get_expired_sessions",
    "get_other_active_sessions",
]