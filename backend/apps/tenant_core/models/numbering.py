# apps/tenant_core/models/numbering.py

from django.db import models

from apps.shared.base_models import (
    UUIDModel,
    TimeStampedModel,
)

from .organization import Organization


class NumberSequence(
    UUIDModel,
    TimeStampedModel,
):
    """
    Stores numbering sequences for different
    document types within an organization.

    Examples:

        STUDENT
        ADMISSION
        INVOICE
        RECEIPT
        PAYMENT
    """

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="number_sequences",
    )

    code = models.CharField(
        max_length=50,
    )

    prefix = models.CharField(
        max_length=20,
        blank=True,
    )

    suffix = models.CharField(
        max_length=20,
        blank=True,
    )

    next_number = models.PositiveIntegerField(
        default=1,
    )

    padding = models.PositiveSmallIntegerField(
        default=6,
    )

    class Meta:
        db_table = "number_sequences"

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "organization",
                    "code",
                ],
                name="unique_sequence_per_organization",
            ),
        ]

    def __str__(self):
        return f"{self.organization.name} - {self.code}"
