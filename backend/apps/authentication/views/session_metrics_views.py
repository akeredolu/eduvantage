# apps/authentication/views/session_metrics_views.py

from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.authentication.selectors.session_metrics_selectors import SessionMetricsSelector
from apps.authentication.serializers.session_metrics_serializer import RealtimePresenceMetricsSerializer


class RealtimePresenceMetricsAPIView(APIView):
    """
    API endpoint returning counts for Active Teachers, Students Online, 
    and Currently Active Sessions within the active tenant context.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
        # Allow optional override of threshold via query parameter (?minutes=10)
        try:
            minutes = int(request.query_params.get("minutes", 5))
        except (ValueError, TypeError):
            minutes = 5

        tenant = getattr(request, "tenant", None)
        metrics_data = SessionMetricsSelector.get_realtime_presence_metrics(
            tenant=tenant,
            minutes=minutes,
        )

        serializer = RealtimePresenceMetricsSerializer(metrics_data)
        return Response(serializer.data, status=status.HTTP_200_OK)
