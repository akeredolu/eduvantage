# apps/tenant_core/models/permission.py

from django.db import models

from apps.shared.base_models import (
    TimeStampedModel,
    UUIDModel,
)


class Permission(UUIDModel, TimeStampedModel):
    """
    Represents an atomic platform authorization capability.

    Examples:

        students.view
        students.create
        students.update
        students.delete
    """

    code = models.CharField(
        max_length=120,
        unique=True,
        
    )

    name = models.CharField(
        max_length=200,
    )

    description = models.TextField(
        blank=True,
    )

    class Meta:
        db_table = "permissions"

        ordering = [
            "code",
        ]

    def __str__(self):
        return self.code