# apps/authentication/serializers/session_metrics_serializer.py

from rest_framework import serializers


class RealtimePresenceMetricsSerializer(serializers.Serializer):
    active_sessions = serializers.IntegerField()
    total_online_users = serializers.IntegerField()
    active_teachers = serializers.IntegerField()
    students_online = serializers.IntegerField()
    threshold_minutes = serializers.IntegerField()
