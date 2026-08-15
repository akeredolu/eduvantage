from django.db import models

from apps.shared.base_models import TimeStampedModel, UUIDModel
from apps.platform_core.models import Tenant
from apps.tenant_core.models import Organization, School, Campus, AcademicYear


class AcademicSession(UUIDModel, TimeStampedModel):
    """
    Represents an operational academic session for a school/campus.

    Example:
    2026/2027 Academic Session
    """

    class Status(models.TextChoices):
        UPCOMING = "UPCOMING", "Upcoming"
        ACTIVE = "ACTIVE", "Active"
        CLOSED = "CLOSED", "Closed"

    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="academic_sessions",
    )

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="academic_sessions",
    )

    school = models.ForeignKey(
        School,
        on_delete=models.CASCADE,
        related_name="academic_sessions",
    )

    campus = models.ForeignKey(
        Campus,
        on_delete=models.CASCADE,
        related_name="academic_sessions",
    )

    academic_year = models.ForeignKey(
        AcademicYear,
        on_delete=models.CASCADE,
        related_name="sessions",
    )

    name = models.CharField(
        max_length=100,
    )

    code = models.CharField(
        max_length=50,
    )

    start_date = models.DateField()

    end_date = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.UPCOMING,
    )

    class Meta:
        db_table = "academic_sessions"
        ordering = ["-start_date"]
        constraints = [
            models.UniqueConstraint(
                fields=["school", "name"],
                name="unique_session_name_per_school",
            ),
            models.UniqueConstraint(
                fields=["school", "code"],
                name="unique_session_code_per_school",
            ),
        ]
        indexes = [
            models.Index(
                fields=["school", "status"],
                name="acad_sess_school_st",
            ),
            models.Index(
                fields=["academic_year", "status"],
                name="acad_sess_year_st",
            ),
        ]

    def __str__(self):
        return f"{self.school.code} - {self.name}"
