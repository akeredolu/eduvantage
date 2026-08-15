from django.db import models

from apps.shared.base_models import (
    TimeStampedModel,
    UUIDModel,
)
from apps.platform_core.models import Tenant
from apps.tenant_core.models import Organization, School, Campus
from apps.student_core.models import Student
from apps.academic_core.models import AcademicSession
from apps.class_core.models import SchoolClass


class Enrollment(UUIDModel, TimeStampedModel):
    """
    Represents a student's enrollment in a school class
    for a specific academic session.
    """

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        COMPLETED = "COMPLETED", "Completed"
        WITHDRAWN = "WITHDRAWN", "Withdrawn"
        TRANSFERRED = "TRANSFERRED", "Transferred"

    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="enrollments",
    )

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="enrollments",
    )

    school = models.ForeignKey(
        School,
        on_delete=models.CASCADE,
        related_name="enrollments",
    )

    campus = models.ForeignKey(
        Campus,
        on_delete=models.CASCADE,
        related_name="enrollments",
    )

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="enrollments",
    )

    academic_session = models.ForeignKey(
        AcademicSession,
        on_delete=models.CASCADE,
        related_name="enrollments",
    )

    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.CASCADE,
        related_name="enrollments",
    )

    enrollment_date = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    notes = models.TextField(
        blank=True,
    )

    class Meta:
        db_table = "enrollments"
        ordering = ["-enrollment_date"]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "school",
                    "student",
                    "academic_session",
                ],
                name="unique_student_enrollment_per_session",
            ),
        ]

        indexes = [
            models.Index(
                fields=["school", "academic_session"],
                name="enroll_school_session",
            ),
            models.Index(
                fields=["student", "status"],
                name="enroll_student_status",
            ),
            models.Index(
                fields=["school_class", "status"],
                name="enroll_class_status",
            ),
        ]

    def __str__(self):
        return (
            f"{self.student} - "
            f"{self.school_class} - "
            f"{self.academic_session}"
        )
