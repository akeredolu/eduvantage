# apps/tenant_core/models/organization.py

from django.db import models

from apps.platform_core.models import Tenant

from apps.shared.base_models import (
    UUIDModel,
    TimeStampedModel,
)


class Organization(
    UUIDModel,
    TimeStampedModel,
):
    """
    Represents a parent educational organization
    within a tenant.

    An organization may own and manage multiple schools.
    """

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        SUSPENDED = "SUSPENDED", "Suspended"
        ARCHIVED = "ARCHIVED", "Archived"

    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="organizations",
        null=True,
        blank=True,
    )

    code = models.CharField(
        max_length=30,
        db_index=True,
    )

    name = models.CharField(
        max_length=255,
    )

    legal_name = models.CharField(
        max_length=255,
        blank=True,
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

    alternative_phone = models.CharField(
        max_length=30,
        blank=True,
    )

    website = models.URLField(
        blank=True,
    )

    logo = models.CharField(
        max_length=500,
        blank=True,
    )

    motto = models.CharField(
        max_length=255,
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
        default="Nigeria",
    )

    postal_code = models.CharField(
        max_length=20,
        blank=True,
    )

    timezone = models.CharField(
        max_length=100,
        default="Africa/Lagos",
    )

    currency = models.CharField(
        max_length=10,
        default="NGN",
    )

    language = models.CharField(
        max_length=50,
        default="en",
    )

    date_format = models.CharField(
        max_length=30,
        default="DD/MM/YYYY",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    class Meta:
        db_table = "organizations"

        ordering = [
            "name",
        ]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "tenant",
                    "code",
                ],
                name="unique_organization_code_per_tenant",
            ),
        ]

    def __str__(self):
        return f"{self.code} - {self.name}"