import uuid

from django.db import transaction

from apps.platform_core.infrastructure.schema_manager import (
    SchemaManager,
)
from apps.platform_core.models import Tenant
from apps.platform_core.repositories.tenant_repository import (
    TenantRepository,
)


class TenantProvisioningError(Exception):
    """Raised when tenant provisioning fails."""


class TenantProvisioningService:
    """
    Application service responsible for tenant provisioning.
    """

    @staticmethod
    def generate_schema_name(
        tenant_id,
    ) -> str:
        return f"tenant_{tenant_id.hex}"

    @classmethod
    @transaction.atomic
    def provision(
        cls,
        *,
        name: str,
        slug: str,
    ) -> Tenant:

        tenant_id = uuid.uuid4()

        schema_name = cls.generate_schema_name(
            tenant_id
        )

        tenant = TenantRepository.create(
            tenant_id=tenant_id,
            name=name,
            slug=slug,
            schema_name=schema_name,
            status=Tenant.Status.PROVISIONING,
        )

        try:
            SchemaManager.create_for_tenant(
                tenant
            )

            tenant.status = Tenant.Status.ACTIVE

            TenantRepository.save(
                tenant,
                update_fields=[
                    "status",
                    "updated_at",
                ],
            )

            return tenant

        except Exception as exc:
            raise TenantProvisioningError(
                f"Unable to provision tenant "
                f"'{name}': {exc}"
            ) from exc
