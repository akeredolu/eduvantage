from typing import Optional

from apps.platform_core.models import Tenant


class TenantRepository:
    """
    Repository responsible for Tenant persistence and retrieval.
    """

    @staticmethod
    def create(
        *,
        tenant_id,
        name: str,
        slug: str,
        schema_name: str,
        status: str = Tenant.Status.PROVISIONING,
    ) -> Tenant:
        return Tenant.objects.create(
            id=tenant_id,
            name=name,
            slug=slug,
            schema_name=schema_name,
            status=status,
        )

    @staticmethod
    def get_by_slug(slug: str) -> Optional[Tenant]:
        return (
            Tenant.objects
            .filter(slug=slug)
            .first()
        )

    @staticmethod
    def get_active_by_slug(
        slug: str,
    ) -> Optional[Tenant]:
        return (
            Tenant.objects
            .filter(
                slug=slug,
                status=Tenant.Status.ACTIVE,
            )
            .first()
        )

    @staticmethod
    def get_by_id(
        tenant_id,
    ) -> Optional[Tenant]:
        return (
            Tenant.objects
            .filter(id=tenant_id)
            .first()
        )

    @staticmethod
    def save(
        tenant: Tenant,
        *,
        update_fields=None,
    ) -> Tenant:
        tenant.save(
            update_fields=update_fields
        )

        return tenant
