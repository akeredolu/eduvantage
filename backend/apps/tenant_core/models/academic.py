from django.db import models

from apps.shared.base_models import (
    TimeStampedModel,
    UUIDModel,
)
from .organization import Organization


class AcademicYear(UUIDModel, TimeStampedModel):
    """
    Represents an academic year within an organization.
    Example: 2026/2027
    """

    class Status(models.TextChoices):
        UPCOMING = "UPCOMING", "Upcoming"
        ACTIVE = "ACTIVE", "Active"
        COMPLETED = "COMPLETED", "Completed"

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="academic_years",
    )

    name = models.CharField(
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
        db_table = "academic_years"
        ordering = ["-start_date"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "name"],
                name="unique_academic_year_per_organization",
            ),
        ]

    def __str__(self):
        return self.name


class AcademicTerm(UUIDModel, TimeStampedModel):
    """
    Represents a term/semester within an academic year.
    """

    class Status(models.TextChoices):
        UPCOMING = "UPCOMING", "Upcoming"
        ACTIVE = "ACTIVE", "Active"
        CLOSED = "CLOSED", "Closed"

    academic_year = models.ForeignKey(
        AcademicYear,
        on_delete=models.CASCADE,
        related_name="terms",
    )

    name = models.CharField(
        max_length=100,
    )

    start_date = models.DateField()

    end_date = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.UPCOMING,
    )

    order = models.PositiveSmallIntegerField(
        default=1,
    )

    class Meta:
        db_table = "academic_terms"
        ordering = ["order"]
        constraints = [
            models.UniqueConstraint(
                fields=["academic_year", "order"],
                name="unique_term_order_per_year",
            ),
            models.UniqueConstraint(
                fields=["academic_year", "name"],
                name="unique_term_name_per_year",
            ),
        ]

    def __str__(self):
        return f"{self.academic_year.name} - {self.name}"