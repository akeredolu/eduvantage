from django.conf import settings
from django.db import models

from apps.shared.base_models import (
    UUIDModel,
    TimeStampedModel,
)

from .organization import Organization


class School(UUIDModel, TimeStampedModel):
    """
    Represents an individual school belonging to an organization.

    An organization may contain multiple schools.
    """

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        INACTIVE = "INACTIVE", "Inactive"
        ARCHIVED = "ARCHIVED", "Archived"

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="schools",
    )

    code = models.CharField(
        max_length=30,
    )

    name = models.CharField(
        max_length=255,
    )

    short_name = models.CharField(
        max_length=100,
        blank=True,
    )

    email = models.EmailField(
        blank=True,
    )

    phone = models.CharField(
        max_length=30,
        blank=True,
    )

    principal = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="managed_schools",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    class Meta:
        db_table = "schools"
        ordering = ["name"]

        constraints = [
            models.UniqueConstraint(
                fields=["organization", "code"],
                name="unique_school_code_per_organization",
            ),
        ]

    def __str__(self):
        return f"{self.code} - {self.name}"