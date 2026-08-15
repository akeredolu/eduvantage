from django.db import models

from apps.platform_core.models import Tenant
from apps.shared.base_models import TimeStampedModel, UUIDModel
from apps.tenant_core.models import Organization, School, Campus
from apps.academic_core.models import AcademicSession


class SchoolClass(UUIDModel, TimeStampedModel):
    """
    Represents a class/form/grade within a school.

    A class belongs to a school and campus and is associated
    with an academic session.
    """

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        INACTIVE = "INACTIVE", "Inactive"

    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="school_classes",
    )

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="school_classes",
    )

    school = models.ForeignKey(
        School,
        on_delete=models.CASCADE,
        related_name="school_classes",
    )

    campus = models.ForeignKey(
        Campus,
        on_delete=models.CASCADE,
        related_name="school_classes",
    )

    academic_session = models.ForeignKey(
        AcademicSession,
        on_delete=models.CASCADE,
        related_name="school_classes",
    )

    name = models.CharField(
        max_length=100,
    )

    code = models.CharField(
        max_length=50,
    )

    level = models.CharField(
        max_length=50,
        blank=True,
    )

    section = models.CharField(
        max_length=50,
        blank=True,
    )

    capacity = models.PositiveIntegerField(
        default=0,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    class Meta:
        db_table = "school_classes"
        ordering = ["name", "section"]

        constraints = [
            models.UniqueConstraint(
                fields=["school", "academic_session", "name", "section"],
                name="unique_class_per_session",
            ),
            models.UniqueConstraint(
                fields=["school", "academic_session", "code"],
                name="unique_class_code_per_session",
            ),
        ]

        indexes = [
            models.Index(
                fields=["school", "status"],
                name="school_class_school_st",
            ),
            models.Index(
                fields=["academic_session", "status"],
                name="school_class_session_st",
            ),
        ]

    def __str__(self):
        if self.section:
            return f"{self.name} - {self.section}"

        return self.name
