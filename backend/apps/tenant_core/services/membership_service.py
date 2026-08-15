from django.db import transaction
from django.utils import timezone

from apps.tenant_core.models import TenantMembership


class MembershipService:
    """
    Business logic for tenant memberships.
    """

    @staticmethod
    @transaction.atomic
    def create_membership(
        *,
        tenant,
        user,
        role,
        school=None,
        campus=None,
        status=TenantMembership.MembershipStatus.INVITED,
        is_default=False,
        invited_by=None,
    ):
        """
        Create or update a tenant membership.

        Supports tenant-level or school-level membership,
        optional campus assignment, membership lifecycle
        status, default workspace selection, and invitation
        tracking.
        """

        membership, created = TenantMembership.objects.get_or_create(
            tenant=tenant,
            school=school,
            user=user,
            defaults={
                "role": role,
                "campus": campus,
                "status": status,
                "is_default": is_default,
                "invited_by": invited_by,
            },
        )

        if not created:
            membership.role = role
            membership.campus = campus
            membership.status = status
            membership.is_default = is_default
            membership.invited_by = invited_by

            membership.save(
                update_fields=[
                    "role",
                    "campus",
                    "status",
                    "is_default",
                    "invited_by",
                    "updated_at",
                ]
            )

        return membership

    @staticmethod
    @transaction.atomic
    def activate(membership):
        """
        Activate an existing membership.
        """

        now = timezone.now()

        membership.status = TenantMembership.MembershipStatus.ACTIVE
        membership.is_active = True
        membership.activated_at = now

        membership.save(
            update_fields=[
                "status",
                "is_active",
                "activated_at",
                "updated_at",
            ]
        )

        return membership

    @staticmethod
    @transaction.atomic
    def deactivate(membership):
        """
        Deactivate an existing membership.
        """

        membership.is_active = False

        membership.save(
            update_fields=[
                "is_active",
                "updated_at",
            ]
        )

        return membership

    @staticmethod
    @transaction.atomic
    def change_role(
        membership,
        role,
    ):
        """
        Update the role assigned to a tenant membership.
        """

        membership.role = role

        membership.save(
            update_fields=[
                "role",
                "updated_at",
            ]
        )

        return membership
