# apps/tenant_core/services/membership_service.py

from apps.tenant_core.selectors import get_user_membership_for_tenant


def user_has_active_membership(*, user, tenant) -> bool:
    """
    Verifies if a user holds an active, valid membership in a given tenant context.
    """
    if not user.is_authenticated:
        return False

    membership = get_user_membership_for_tenant(user=user, tenant=tenant)
    return membership is not None and membership.is_active
