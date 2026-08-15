from typing import Iterable, List


class RoleResolver:
    """Provides semantic role assertion utilities for a membership."""

    @staticmethod
    def get_role_code(membership) -> str | None:
        """Returns the assigned role code or name for a membership."""
        if not membership or not membership.role:
            return None
        return getattr(membership.role, "code", membership.role.name)

    @classmethod
    def has_role(cls, membership, role_code: str) -> bool:
        """Checks if a membership matches a specific role code or name."""
        current_role = cls.get_role_code(membership)
        if not current_role:
            return False
        return current_role.lower() == role_code.lower()

    @classmethod
    def has_any_role(cls, membership, role_codes: Iterable[str]) -> bool:
        """Checks if a membership matches any of the given role codes."""
        current_role = cls.get_role_code(membership)
        if not current_role:
            return False
        target_roles = {r.lower() for r in role_codes}
        return current_role.lower() in target_roles

    @classmethod
    def has_all_roles(cls, membership, role_codes: Iterable[str]) -> bool:
        """
        Checks if a membership possesses all specified roles.
        (Note: Single role per membership designs return True only if role_codes contains 1 matching item).
        """
        current_role = cls.get_role_code(membership)
        if not current_role:
            return False
        target_roles = {r.lower() for r in role_codes}
        return target_roles == {current_role.lower()}
