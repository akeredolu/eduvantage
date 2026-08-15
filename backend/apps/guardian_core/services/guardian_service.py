from apps.guardian_core.models import Guardian
from apps.guardian_core.repositories import GuardianRepository


class GuardianService:
    """
    Business logic for Guardian management.
    """

    @staticmethod
    def create(**data):
        """
        Create a new guardian.
        """
        return GuardianRepository.create(**data)

    @staticmethod
    def get(pk):
        """
        Retrieve a guardian by primary key.
        """
        return GuardianRepository.get(pk)

    @staticmethod
    def activate(guardian):
        """
        Activate a guardian.
        """
        guardian.status = Guardian.Status.ACTIVE
        guardian.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )
        return guardian

    @staticmethod
    def deactivate(guardian):
        """
        Deactivate a guardian.
        """
        guardian.status = Guardian.Status.INACTIVE
        guardian.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )
        return guardian
