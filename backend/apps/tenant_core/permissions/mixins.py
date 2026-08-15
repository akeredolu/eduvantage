from typing import Iterable, Union

from apps.tenant_core.permissions.exceptions import PermissionDeniedException
from apps.tenant_core.permissions.permission_checker import PermissionChecker


class PermissionRequiredMixin:
    """
    Mixin for Class-Based Views to enforce RBAC permissions.

    Usage:
        class StudentCreateView(PermissionRequiredMixin, CreateView):
            permission_required = "student.create"
    """

    permission_required: Union[str, Iterable[str], None] = None
    require_all_permissions: bool = True

    def get_permission_required(self) -> Union[str, Iterable[str]]:
        if self.permission_required is None:
            raise NotImplementedError(
                f"{self.__class__.__name__} is missing the `permission_required` attribute."
            )
        return self.permission_required

    def dispatch(self, request, *args, **kwargs):
        membership = getattr(request, "membership", None)
        perms = self.get_permission_required()

        if isinstance(perms, str):
            allowed = PermissionChecker.can(membership, perms)
        elif self.require_all_permissions:
            allowed = PermissionChecker.can_all(membership, perms)
        else:
            allowed = PermissionChecker.can_any(membership, perms)

        if not allowed:
            raise PermissionDeniedException(
                message=f"User lacks required permission(s): {perms}",
                permission_code=perms if isinstance(perms, str) else None,
            )

        return super().dispatch(request, *args, **kwargs)
