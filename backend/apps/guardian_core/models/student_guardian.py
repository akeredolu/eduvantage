from django.db import models

from apps.shared.base_models import (
    TimeStampedModel,
    UUIDModel,
)

from apps.student_core.models import Student

from .guardian import Guardian


class StudentGuardian(UUIDModel, TimeStampedModel):
    """
    Associates a guardian with a student.

    A student may have multiple guardians, and a guardian may
    be associated with multiple students.
    """

    class RelationshipType(models.TextChoices):
        FATHER = "FATHER", "Father"
        MOTHER = "MOTHER", "Mother"
        STEP_FATHER = "STEP_FATHER", "Step Father"
        STEP_MOTHER = "STEP_MOTHER", "Step Mother"
        GUARDIAN = "GUARDIAN", "Guardian"
        GRANDPARENT = "GRANDPARENT", "Grandparent"
        UNCLE = "UNCLE", "Uncle"
        AUNT = "AUNT", "Aunt"
        SIBLING = "SIBLING", "Sibling"
        OTHER = "OTHER", "Other"

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="guardian_links",
    )

    guardian = models.ForeignKey(
        Guardian,
        on_delete=models.CASCADE,
        related_name="student_links",
    )

    relationship_type = models.CharField(
        max_length=30,
        choices=RelationshipType.choices,
    )

    is_primary = models.BooleanField(
        default=False,
    )

    is_emergency_contact = models.BooleanField(
        default=False,
    )

    authorized_for_pickup = models.BooleanField(
        default=False,
    )

    notes = models.TextField(
        blank=True,
    )

    class Meta:
        db_table = "student_guardians"

        ordering = [
            "-is_primary",
            "created_at",
        ]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "student",
                    "guardian",
                ],
                name="unique_guardian_per_student",
            ),
        ]

        indexes = [
            models.Index(
                fields=["student", "is_primary"],
                name="student_guardian_primary_idx",
            ),
            models.Index(
                fields=["guardian", "student"],
                name="guardian_student_idx",
            ),
        ]

    def __str__(self):
        return (
            f"{self.guardian} -> "
            f"{self.student.admission_number}"
        )
