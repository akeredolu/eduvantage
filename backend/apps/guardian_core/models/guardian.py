from django.db import models

from apps.shared.base_models import (
    TimeStampedModel,
    UUIDModel,
)


class Guardian(UUIDModel, TimeStampedModel):
    """
    Represents a parent or guardian within the EduVantage platform.

    A guardian may be associated with multiple students through
    StudentGuardian.
    """

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        INACTIVE = "INACTIVE", "Inactive"

    first_name = models.CharField(
        max_length=100,
    )

    middle_name = models.CharField(
        max_length=100,
        blank=True,
    )

    last_name = models.CharField(
        max_length=100,
    )

    relationship = models.CharField(
        max_length=100,
        blank=True,
        help_text="Primary relationship to the student(s).",
    )

    email = models.EmailField(
        blank=True,
    )

    phone = models.CharField(
        max_length=30,
        blank=True,
    )

    alternate_phone = models.CharField(
        max_length=30,
        blank=True,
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
        blank=True,
    )

    postal_code = models.CharField(
        max_length=30,
        blank=True,
    )

    occupation = models.CharField(
        max_length=150,
        blank=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    class Meta:
        db_table = "guardians"

        ordering = [
            "last_name",
            "first_name",
        ]

        indexes = [
            models.Index(
                fields=["last_name", "first_name"],
                name="guardian_name_idx",
            ),
            models.Index(
                fields=["email"],
                name="guardian_email_idx",
            ),
        ]

    def __str__(self):
        return (
            f"{self.first_name} "
            f"{self.last_name}"
        )
