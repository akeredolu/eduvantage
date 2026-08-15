from django.db import models

from apps.shared.base_models import (
    TimeStampedModel,
    UUIDModel,
)

from apps.tenant_core.models import (
    Campus,
    School,
)


class Student(UUIDModel, TimeStampedModel):
    """
    Represents a student within a school.

    Student identity and lifecycle are managed here.
    Academic placement and enrollment belong to Series 5.
    """

    class Status(models.TextChoices):
        APPLICANT = "APPLICANT", "Applicant"
        ACTIVE = "ACTIVE", "Active"
        SUSPENDED = "SUSPENDED", "Suspended"
        WITHDRAWN = "WITHDRAWN", "Withdrawn"
        GRADUATED = "GRADUATED", "Graduated"
        TRANSFERRED = "TRANSFERRED", "Transferred"

    class Gender(models.TextChoices):
        MALE = "MALE", "Male"
        FEMALE = "FEMALE", "Female"
        OTHER = "OTHER", "Other"

    # ---------------------------------------------------------
    # School Context
    # ---------------------------------------------------------

    school = models.ForeignKey(
        School,
        on_delete=models.CASCADE,
        related_name="students",
    )

    campus = models.ForeignKey(
        Campus,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="students",
    )

    # ---------------------------------------------------------
    # Student Identification
    # ---------------------------------------------------------

    admission_number = models.CharField(
        max_length=50,
    )

    student_number = models.CharField(
        max_length=50,
        blank=True,
    )

    # ---------------------------------------------------------
    # Personal Information
    # ---------------------------------------------------------

    first_name = models.CharField(
        max_length=100,
    )

    middle_name = models.CharField(
        max_length=100,
        blank=True,
    )

    last_name = models.CharField(
        max_length=100,
    )

    date_of_birth = models.DateField(
        null=True,
        blank=True,
    )

    gender = models.CharField(
        max_length=20,
        choices=Gender.choices,
        null=True,
        blank=True,
    )

    # ---------------------------------------------------------
    # Contact Information
    # ---------------------------------------------------------

    email = models.EmailField(
        blank=True,
    )

    phone = models.CharField(
        max_length=30,
        blank=True,
    )

    # ---------------------------------------------------------
    # Address
    # ---------------------------------------------------------

    address = models.TextField(
        blank=True,
    )

    city = models.CharField(
        max_length=100,
        blank=True,
    )

    state = models.CharField(
        max_length=100,
        blank=True,
    )

    country = models.CharField(
        max_length=100,
        default="Nigeria",
    )

    postal_code = models.CharField(
        max_length=20,
        blank=True,
    )

    # ---------------------------------------------------------
    # Lifecycle
    # ---------------------------------------------------------

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.APPLICANT,
    )

    admission_date = models.DateField(
        null=True,
        blank=True,
    )

    withdrawal_date = models.DateField(
        null=True,
        blank=True,
    )

    # ---------------------------------------------------------
    # Meta
    # ---------------------------------------------------------

    class Meta:
        db_table = "students"

        ordering = [
            "last_name",
            "first_name",
        ]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "school",
                    "admission_number",
                ],
                name="unique_student_admission_number_per_school",
            ),
        ]

        indexes = [
            models.Index(
                fields=[
                    "school",
                    "status",
                ],
                name="student_school_status_idx",
            ),
            models.Index(
                fields=[
                    "last_name",
                    "first_name",
                ],
                name="student_name_idx",
            ),
        ]

    def __str__(self):
        return (
            f"{self.admission_number} - "
            f"{self.first_name} "
            f"{self.last_name}"
        )
