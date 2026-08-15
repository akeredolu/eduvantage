import logging
from typing import Set

from django.core.cache import cache

logger = logging.getLogger(__name__)

CACHE_TTL = 3600  # 1 hour default TTL
CACHE_KEY_PREFIX = "rbac:perms:"


class PermissionCache:
    """Caching service for resolved membership permissions."""

    @staticmethod
    def _make_key(membership_id: str) -> str:
        return f"{CACHE_KEY_PREFIX}{membership_id}"

    @classmethod
    def get_permissions(cls, membership_id: str) -> Set[str] | None:
        """Retrieves cached permission codes set for a given membership ID."""
        key = cls._make_key(membership_id)
        cached_data = cache.get(key)
        if cached_data is not None:
            return set(cached_data)
        return None

    @classmethod
    def set_permissions(
        cls, membership_id: str, permissions: Set[str], timeout: int = CACHE_TTL
    ) -> None:
        """Caches permission codes set for a given membership ID."""
        key = cls._make_key(membership_id)
        cache.set(key, list(permissions), timeout=timeout)

    @classmethod
    def invalidate(cls, membership_id: str) -> None:
        """Invalidates cached permission set when roles or permissions change."""
        key = cls._make_key(membership_id)
        cache.delete(key)
        logger.info("Invalidated RBAC permission cache for membership %s", membership_id)
