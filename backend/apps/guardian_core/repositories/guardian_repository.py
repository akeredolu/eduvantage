from typing import Optional

from apps.guardian_core.models import Guardian


class GuardianRepository:
    """
    Repository responsible for Guardian persistence
    and common Guardian queries.
    """

    @staticmethod
    def create(**kwargs) -> Guardian:
        return Guardian.objects.create(**kwargs)

    @staticmethod
    def get(pk) -> Guardian:
        return Guardian.objects.get(pk=pk)

    @staticmethod
    def get_by_email(
        email: str,
    ) -> Optional[Guardian]:
        return (
            Guardian.objects
            .filter(email=email)
            .first()
        )

    @staticmethod
    def list_active():
        return (
            Guardian.objects
            .filter(
                status=Guardian.Status.ACTIVE,
            )
            .order_by(
                "last_name",
                "first_name",
            )
        )

    @staticmethod
    def list_all():
        return (
            Guardian.objects
            .all()
            .order_by(
                "last_name",
                "first_name",
            )
        )

    @staticmethod
    def save(
        guardian: Guardian,
    ) -> Guardian:
        guardian.save()
        return guardian
