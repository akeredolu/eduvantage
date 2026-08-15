# apps/authentication/selectors/session_metrics_selectors.py

from datetime import timedelta

from django.utils import timezone

from apps.authentication.models import UserSession


class SessionMetricsSelector:
    """
    Read-only selector for real-time authentication session metrics.

    This selector intentionally contains NO business-domain knowledge
    (teacher, student, parent, etc.). Those concepts are introduced
    in Series 3.
    """

    @classmethod
    def get_realtime_presence_metrics(cls, tenant=None, minutes=5):
        window_start = timezone.now() - timedelta(minutes=minutes)

        qs = UserSession.objects.filter(
            is_active=True,
            last_activity__gte=window_start,
        )

        if tenant is not None:
            qs = qs.filter(tenant=tenant)

        active_sessions = qs.count()

        total_online_users = (
            qs.values("user_id")
            .distinct()
            .count()
        )

        return {
            "active_sessions": active_sessions,
            "total_online_users": total_online_users,
        }