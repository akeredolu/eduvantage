import uuid

from django.db import models

from apps.academic_core.models import AcademicSession
from apps.platform_core.models import Tenant
from apps.subject_core.models import Subject
from apps.tenant_core.models import Campus, Organization, School
from apps.class_core.models import SchoolClass


class ClassSubject(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        INACTIVE = "INACTIVE", "Inactive"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
        help_text="Timestamp when the record was created.",
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        db_index=True,
        help_text="Timestamp when the record was last updated.",
    )

    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="class_subject_assignments",
    )

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="class_subject_assignments",
    )

    school = models.ForeignKey(
        School,
        on_delete=models.CASCADE,
        related_name="class_subject_assignments",
    )

    campus = models.ForeignKey(
        Campus,
        on_delete=models.CASCADE,
        related_name="class_subject_assignments",
    )

    academic_session = models.ForeignKey(
        AcademicSession,
        on_delete=models.CASCADE,
        related_name="class_subject_assignments",
    )

    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.CASCADE,
        related_name="subject_assignments",
    )

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="class_assignments",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    class Meta:
        db_table = "class_subject_assignments"
        ordering = ["school_class", "subject"]

        constraints = [
            models.UniqueConstraint(
                fields=(
                    "school",
                    "academic_session",
                    "school_class",
                    "subject",
                ),
                name="unique_subject_per_class_session",
            ),
        ]

        indexes = [
            models.Index(
                fields=["school", "academic_session"],
                name="class_sub_school_sess",
            ),
            models.Index(
                fields=["school_class", "status"],
                name="class_sub_class_st",
            ),
            models.Index(
                fields=["subject", "status"],
                name="class_sub_subject_st",
            ),
        ]

    def __str__(self):
        return (
            f"{self.school_class.code} - "
            f"{self.subject.code}"
        )
