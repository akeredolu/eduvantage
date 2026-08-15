import uuid

from django.db import models


class Tenant(models.Model):
    """
    Represents an EduVantage platform tenant.

    A tenant normally represents one educational organization
    operating within the EduVantage platform.
    """

    class Status(models.TextChoices):
        PROVISIONING = "PROVISIONING", "Provisioning"
        ACTIVE = "ACTIVE", "Active"
        SUSPENDED = "SUSPENDED", "Suspended"
        ARCHIVED = "ARCHIVED", "Archived"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    name = models.CharField(
        max_length=255,
    )

    slug = models.SlugField(
        max_length=100,
        unique=True,
    )

    schema_name = models.CharField(
        max_length=63,
        unique=True,
        editable=False,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PROVISIONING,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        db_table = "tenants"
        ordering = ["name"]

    def __str__(self):
        return self.name
    
    
class TenantMigration(models.Model):
    """
    Central registry tracking migrations successfully applied
    to individual EduVantage tenants.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="migration_records",
    )

    app_label = models.CharField(
        max_length=100,
    )

    migration_name = models.CharField(
        max_length=255,
    )

    applied_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        db_table = "tenant_migrations"

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "tenant",
                    "app_label",
                    "migration_name",
                ],
                name="unique_tenant_migration",
            ),
        ]

        indexes = [
            models.Index(
                fields=[
                    "tenant",
                    "app_label",
                ],
                name="tenant_migration_lookup",
            ),
            models.Index(
                fields=[
                    "app_label",
                    "migration_name",
                ],
                name="migration_version_lookup",
            ),
        ]

        ordering = [
            "applied_at",
        ]

    def __str__(self):
        return (
            f"{self.tenant.slug} :: "
            f"{self.app_label} :: "
            f"{self.migration_name}"
        )