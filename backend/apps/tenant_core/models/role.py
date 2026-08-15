# apps/tenant_core/models/role.py

from django.db import models

from apps.platform_core.models import Tenant
from apps.shared.base_models import (
    TimeStampedModel,
    UUIDModel,
)


class Role(UUIDModel, TimeStampedModel):
    """
    Represents a role within a tenant.

    A tenant can define its own roles, for example:

        Super Administrator
        School Administrator
        Principal
        Vice Principal
        Teacher
        Accountant
        Librarian
        Parent
        Student

    Permissions are attached to roles through RolePermission.
    """

    tenant = models.ForeignKey(
        Tenant,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="roles",
    )

    name = models.CharField(
        max_length=100,
    )

    code = models.CharField(
        max_length=100,
        null=True,
        blank=True,
    )

    description = models.TextField(
        blank=True,
    )

    is_system = models.BooleanField(
        default=False,
        help_text=(
            "Marks roles that are provisioned by the EduVantage "
            "platform and should not be freely deleted."
        ),
    )

    is_active = models.BooleanField(
        default=True,
    )

    class Meta:
        db_table = "roles"

        ordering = [
            "name",
        ]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "tenant",
                    "code",
                ],
                name="unique_role_code_per_tenant",
            ),
            models.UniqueConstraint(
                fields=[
                    "tenant",
                    "name",
                ],
                name="unique_role_name_per_tenant",
            ),
        ]

    def __str__(self):
        return f"{self.tenant.name} - {self.name}"
