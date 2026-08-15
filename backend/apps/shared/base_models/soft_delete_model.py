from django.db import models
from django.utils import timezone


class SoftDeleteModel(models.Model):
    """
    Abstract model providing soft-delete capability.
    """

    is_deleted = models.BooleanField(
        default=False,
        db_index=True,
    )

    deleted_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    class Meta:
        abstract = True

    def soft_delete(self):
        """
        Mark the object as deleted without removing it
        from the database.
        """
        self.is_deleted = True
        self.deleted_at = timezone.now()

        self.save(
            update_fields=[
                "is_deleted",
                "deleted_at",
            ]
        )

    def restore(self):
        """
        Restore a previously soft-deleted object.
        """
        self.is_deleted = False
        self.deleted_at = None

        self.save(
            update_fields=[
                "is_deleted",
                "deleted_at",
            ]
        )
