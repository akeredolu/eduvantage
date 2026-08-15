from django.db import models

from apps.shared.base_models import (
    TimeStampedModel,
    UUIDModel,
)

from apps.platform_core.models import Tenant
from apps.tenant_core.models import (
    Campus,
    Organization,
    School,
)


class AdmissionApplication(UUIDModel, TimeStampedModel):
    """
    Represents an application submitted for admission
    into a school within an organization.
    """

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SUBMITTED = "SUBMITTED", "Submitted"
        UNDER_REVIEW = "UNDER_REVIEW", "Under Review"
        ACCEPTED = "ACCEPTED", "Accepted"
        REJECTED = "REJECTED", "Rejected"
        WITHDRAWN = "WITHDRAWN", "Withdrawn"

    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="admission_applications",
    )

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="admission_applications",
    )

    school = models.ForeignKey(
        School,
        on_delete=models.CASCADE,
        related_name="admission_applications",
    )

    campus = models.ForeignKey(
        Campus,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="admission_applications",
    )

    application_number = models.CharField(
        max_length=50,
    )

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
        max_length=30,
        blank=True,
    )

    email = models.EmailField(
        blank=True,
    )

    phone = models.CharField(
        max_length=30,
        blank=True,
    )

    address = models.TextField(
        blank=True,
    )

    application_date = models.DateField(
        auto_now_add=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
    )

    reviewed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    reviewed_by = models.ForeignKey(
        "identity_core.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="reviewed_admission_applications",
    )

    decision_notes = models.TextField(
        blank=True,
    )

    class Meta:
        db_table = "admission_applications"

        ordering = [
            "-application_date",
            "-created_at",
        ]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "school",
                    "application_number",
                ],
                name="unique_application_number_per_school",
            ),
        ]

        indexes = [
            models.Index(
                fields=[
                    "school",
                    "status",
                ],
                name="admission_school_status_idx",
            ),
            models.Index(
                fields=[
                    "last_name",
                    "first_name",
                ],
                name="admission_applicant_name_idx",
            ),
        ]

    def __str__(self):
        return (
            f"{self.application_number} - "
            f"{self.first_name} {self.last_name}"
        )
