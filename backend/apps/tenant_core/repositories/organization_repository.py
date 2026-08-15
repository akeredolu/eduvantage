from typing import Optional

from apps.tenant_core.models import Organization


class OrganizationRepository:
    """
    Repository responsible for Organization persistence.
    """

    @staticmethod
    def create(**kwargs) -> Organization:
        return Organization.objects.create(**kwargs)

    @staticmethod
    def get(pk) -> Organization:
        return Organization.objects.get(pk=pk)

    @staticmethod
    def get_by_code(code: str) -> Optional[Organization]:
        return (
            Organization.objects
            .filter(code=code)
            .first()
        )

    @staticmethod
    def first() -> Optional[Organization]:
        return (
            Organization.objects
            .order_by("created_at")
            .first()
        )

    @staticmethod
    def exists(code: str) -> bool:
        return (
            Organization.objects
            .filter(code=code)
            .exists()
        )

    @staticmethod
    def list():
        return (
            Organization.objects
            .all()
            .order_by("name")
        )

    @staticmethod
    def save(
        organization: Organization,
    ) -> Organization:
        organization.save()
        return organization