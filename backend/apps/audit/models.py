# apps/audit/models.py

import uuid
from django.conf import settings
from django.db import models
from apps.shared.base_models import TimeStampedModel


class AuditEvent(TimeStampedModel):
    """
    Unified platform audit log entry.
    Captures multi-tenant resource mutations, access logs, and administrative actions.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    tenant = models.ForeignKey(
        "platform_core.Tenant",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )

    action = models.CharField(
        max_length=150,
    )

    resource = models.CharField(
        max_length=150,
    )

    object_id = models.CharField(
        max_length=100,
        blank=True,
    )

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
    )

    user_agent = models.TextField(
        blank=True,
    )

    metadata = models.JSONField(
        default=dict,
        blank=True,
    )

    class Meta:
        ordering = [
            "-created_at",
        ]
        db_table = "audit_events"

    def __str__(self):
        return f"{self.action} - {self.resource}"
