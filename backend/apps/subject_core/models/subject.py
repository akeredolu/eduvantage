from django.db import models

from apps.shared.base_models import (
    TimeStampedModel,
    UUIDModel,
)

from apps.platform_core.models import Tenant
from apps.tenant_core.models import Organization, School


class Subject(UUIDModel, TimeStampedModel):
    """
    Represents an academic subject offered by a school.
    """

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        INACTIVE = "INACTIVE", "Inactive"

    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="subjects",
    )

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="subjects",
    )

    school = models.ForeignKey(
        School,
        on_delete=models.CASCADE,
        related_name="subjects",
    )

    name = models.CharField(
        max_length=100,
    )

    code = models.CharField(
        max_length=50,
    )

    description = models.TextField(
        blank=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    class Meta:
        db_table = "subjects"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["school", "name"],
                name="unique_subject_name_per_school",
            ),
            models.UniqueConstraint(
                fields=["school", "code"],
                name="unique_subject_code_per_school",
            ),
        ]
        indexes = [
            models.Index(
                fields=["school", "status"],
                name="subject_school_status_idx",
            ),
            models.Index(
                fields=["name"],
                name="subject_name_idx",
            ),
        ]

    def __str__(self):
        return f"{self.name} ({self.code})"
