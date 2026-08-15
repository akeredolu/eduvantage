# apps/tenant_core/models/campus.py

from django.db import models

from apps.shared.base_models import (
    TimeStampedModel,
    UUIDModel,
)
from .school import School


class Campus(UUIDModel, TimeStampedModel):
    """
    Represents a physical or virtual campus belonging to a school.

    A school may have multiple campuses.
    """

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        INACTIVE = "INACTIVE", "Inactive"
        ARCHIVED = "ARCHIVED", "Archived"

    school = models.ForeignKey(
    School,
    null=True,
    blank=True,
    on_delete=models.CASCADE,
    related_name="campuses",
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

    campus_type = models.CharField(
        max_length=50,
        default="PHYSICAL",
    )

    address = models.TextField(
        blank=True,
    )

    city = models.CharField(
        max_length=100,
        blank=True,
    )

    state = models.CharField(
        max_length=100,
        blank=True,
    )

    country = models.CharField(
        max_length=100,
        default="Nigeria",
    )

    postal_code = models.CharField(
        max_length=20,
        blank=True,
    )

    phone = models.CharField(
        max_length=30,
        blank=True,
    )

    email = models.EmailField(
        blank=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    class Meta:
        db_table = "campuses"

        ordering = [
            "name",
        ]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "school",
                    "code",
                ],
                name="unique_campus_code_per_school",
            ),
        ]

    def __str__(self):
        return f"{self.school.name} - {self.name}"