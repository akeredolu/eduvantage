from django.db import models

from apps.shared.base_models import UUIDModel

from .permission import Permission
from .role import Role


class RolePermission(UUIDModel):
    """
    Assigns permissions to roles.

    A role may have many permissions, and a permission
    may belong to many roles.
    """

    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name="role_permissions",
    )

    permission = models.ForeignKey(
        Permission,
        on_delete=models.CASCADE,
        related_name="permission_roles",
    )

    class Meta:
        db_table = "role_permissions"
        constraints = [
            models.UniqueConstraint(
                fields=["role", "permission"],
                name="unique_permission_per_role",
            ),
        ]

    def __str__(self):
        return f"{self.role.name} -> {self.permission.code}"