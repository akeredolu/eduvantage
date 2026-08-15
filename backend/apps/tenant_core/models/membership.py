# apps/tenant_core/models/membership.py

from django.conf import settings
from django.db import models, transaction

from apps.platform_core.models import Tenant
from apps.shared.base_models import (
    TimeStampedModel,
    UUIDModel,
)

from .campus import Campus
from .role import Role
from .school import School


class TenantMembership(UUIDModel, TimeStampedModel):
    """
    Enterprise-grade membership model connecting users to
    specific schools within a tenant.

    A user may belong to multiple schools and may have
    different roles in different schools.

    The membership also supports:
    - lifecycle states
    - optional campus assignment
    - default workspace selection
    - activity tracking
    - invitation tracking
    - membership lifecycle timestamps
    """

    class MembershipStatus(models.TextChoices):
        INVITED = "INVITED", "Invited"
        ACTIVE = "ACTIVE", "Active"
        SUSPENDED = "SUSPENDED", "Suspended"
        LEFT = "LEFT", "Left"
        REMOVED = "REMOVED", "Removed"

    # ---------------------------------------------------------
    # Tenant / School Context
    # ---------------------------------------------------------

    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="memberships",
    )

    school = models.ForeignKey(
    School,
    null=True,
    blank=True,
    on_delete=models.CASCADE,
    related_name="memberships",
)

    campus = models.ForeignKey(
        Campus,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="memberships",
        help_text="Optional primary campus assignment within the school.",
    )

    # ---------------------------------------------------------
    # User / Role
    # ---------------------------------------------------------

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tenant_memberships",
    )

    role = models.ForeignKey(
        Role,
        on_delete=models.PROTECT,
        related_name="memberships",
    )

    # ---------------------------------------------------------
    # Membership Lifecycle
    # ---------------------------------------------------------

    status = models.CharField(
        max_length=20,
        choices=MembershipStatus.choices,
        default=MembershipStatus.INVITED,
    )

    is_active = models.BooleanField(
        default=True,
    )

    # ---------------------------------------------------------
    # Default Workspace
    # ---------------------------------------------------------

    is_default = models.BooleanField(
        default=False,
        help_text=(
            "Designates this school as the user's primary "
            "workspace within this tenant."
        ),
    )

    # ---------------------------------------------------------
    # Activity Tracking
    # ---------------------------------------------------------

    last_activity = models.DateTimeField(
        null=True,
        blank=True,
    )

    # ---------------------------------------------------------
    # Invitation / Lifecycle Timestamps
    # ---------------------------------------------------------

    invited_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    accepted_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    joined_at = models.DateTimeField(
        auto_now_add=True,
    )

    activated_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    suspended_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    removed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    # ---------------------------------------------------------
    # Invitation Metadata
    # ---------------------------------------------------------

    invited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="sent_membership_invitations",
    )

    # ---------------------------------------------------------
    # Meta
    # ---------------------------------------------------------

    class Meta:
        db_table = "tenant_memberships"

        ordering = [
            "-joined_at",
        ]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "tenant",
                    "school",
                    "user",
                ],
                name="unique_user_membership_per_school",
            ),
        ]

    # ---------------------------------------------------------
    # String Representation
    # ---------------------------------------------------------

    def __str__(self):
        return (
            f"{self.user.email} "
            f"[{self.role.name}] "
            f"@ {self.school.name}"
        )

    # ---------------------------------------------------------
    # Save
    # ---------------------------------------------------------

    def save(self, *args, **kwargs):
        """
        Ensure a user has only one default school
        within a particular tenant.

        A user may still have a default school in another
        tenant because tenant boundaries are independent.
        """

        if self.is_default:
            with transaction.atomic():
                TenantMembership.objects.filter(
                    tenant=self.tenant,
                    user=self.user,
                    is_default=True,
                ).exclude(
                    pk=self.pk,
                ).update(
                    is_default=False,
                )

                super().save(*args, **kwargs)

        else:
            super().save(*args, **kwargs)
