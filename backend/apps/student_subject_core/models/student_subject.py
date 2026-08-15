import uuid

from django.db import models

from apps.enrollment_core.models import Enrollment
from apps.class_subject_core.models import ClassSubject


class StudentSubject(models.Model):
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

    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.CASCADE,
        related_name="student_subjects",
    )

    class_subject = models.ForeignKey(
        ClassSubject,
        on_delete=models.CASCADE,
        related_name="student_subjects",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    class Meta:
        db_table = "student_subjects"

        ordering = [
            "enrollment",
            "class_subject",
        ]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "enrollment",
                    "class_subject",
                ],
                name="unique_student_subject_per_enrollment",
            ),
        ]

        indexes = [
            models.Index(
                fields=[
                    "enrollment",
                    "status",
                ],
                name="student_sub_enroll_st",
            ),
            models.Index(
                fields=[
                    "class_subject",
                    "status",
                ],
                name="student_sub_classsub_st",
            ),
        ]

    def __str__(self):
        return (
            f"{self.enrollment.student} - "
            f"{self.class_subject.subject}"
        )
