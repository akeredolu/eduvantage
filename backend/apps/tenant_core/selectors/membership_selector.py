# apps/tenant_core/selectors/membership_selector.py

from apps.tenant_core.models import TenantMembership


def get_user_memberships(user):
    """
    Fetch all active tenant memberships for a specific user.
    """
    return (
        TenantMembership.objects.filter(
            user=user,
            is_active=True,
        ).select_related(
            "tenant",
            "role",
        )
    )


def get_tenant_memberships(tenant):
    """
    Fetch all active memberships for a specific tenant.
    """
    return (
        TenantMembership.objects.filter(
            tenant=tenant,
            is_active=True,
        ).select_related(
            "user",
            "role",
        )
    )


def get_membership(*, tenant, user):
    """
    Retrieve a single active membership for a specific user and tenant.
    """
    return (
        TenantMembership.objects.filter(
            tenant=tenant,
            user=user,
            is_active=True,
        )
        .select_related(
            "tenant",
            "user",
            "role",
        )
        .first()
    )


class MembershipSelector:
    """
    Read operations for tenant memberships.
    Encapsulates optimized query logic with select_related.
    """

    @staticmethod
    def for_user(user):
        """
        Fetch all active tenant memberships for a specific user.
        """
        return get_user_memberships(user)

    @staticmethod
    def for_tenant(tenant):
        """
        Fetch all active memberships for a specific tenant.
        """
        return get_tenant_memberships(tenant)

    @staticmethod
    def get(*, tenant, user):
        """
        Retrieve a single active membership for a specific user and tenant.
        """
        return get_membership(tenant=tenant, user=user)
