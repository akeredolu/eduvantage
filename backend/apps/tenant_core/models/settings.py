# apps/tenant_core/models/settings.py

from django.db import models

from apps.shared.base_models import (
    UUIDModel,
    TimeStampedModel,
)

from .organization import Organization


class OrganizationSettings(
    UUIDModel,
    TimeStampedModel,
):
    """
    Stores configurable settings for an organization.
    """

    class GradingSystem(models.TextChoices):
        PERCENTAGE = "PERCENTAGE", "Percentage"
        GPA = "GPA", "GPA"
        LETTER = "LETTER", "Letter Grade"

    class AttendanceSystem(models.TextChoices):
        DAILY = "DAILY", "Daily"
        PERIOD = "PERIOD", "Period"

    organization = models.OneToOneField(
        Organization,
        on_delete=models.CASCADE,
        related_name="settings",
    )

    grading_system = models.CharField(
        max_length=30,
        choices=GradingSystem.choices,
        default=GradingSystem.PERCENTAGE,
    )

    attendance_system = models.CharField(
        max_length=30,
        choices=AttendanceSystem.choices,
        default=AttendanceSystem.DAILY,
    )

    enable_parent_portal = models.BooleanField(
        default=True,
    )

    enable_student_portal = models.BooleanField(
        default=True,
    )

    enable_sms = models.BooleanField(
        default=False,
    )

    enable_email = models.BooleanField(
        default=True,
    )

    session_timeout_minutes = models.PositiveIntegerField(
        default=30,
    )

    allow_multiple_sessions = models.BooleanField(
        default=False,
    )

    class Meta:
        db_table = "organization_settings"

    def __str__(self):
        return f"Settings - {self.organization.name}"
