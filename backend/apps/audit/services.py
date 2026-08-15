# apps/audit/services.py

from apps.audit.models import AuditEvent


class AuditService:
    """
    Platform-wide audit service for recording system actions across all domains.
    """

    @staticmethod
    def log(
        *,
        tenant=None,
        user=None,
        action: str,
        resource: str,
        object_id: str = "",
        ip_address: str | None = None,
        user_agent: str = "",
        metadata: dict | None = None,
    ) -> AuditEvent:
        """
        Record a generic audit event into the unified audit table.
        """
        return AuditEvent.objects.create(
            tenant=tenant,
            user=user,
            action=action,
            resource=resource,
            object_id=object_id,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata=metadata or {},
        )
