from django.http import JsonResponse

from apps.platform_core.infrastructure.schema_manager import (
    SchemaManager,
)
from apps.platform_core.services.tenant_context import (
    TenantContext,
)
from apps.platform_core.services.tenant_resolver import (
    TenantResolutionError,
    TenantResolver,
)


class TenantContextMiddleware:
    """
    Resolves and activates the tenant for an HTTP request.

    Development tenant identification currently uses:

        X-Tenant-Slug

    Production will use verified domain-to-tenant resolution.
    """

    HEADER_NAME = "HTTP_X_TENANT_SLUG"

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        tenant_slug = request.META.get(
            self.HEADER_NAME
        )

        # Platform-level request.
        if not tenant_slug:
            return self.get_response(request)

        try:
            tenant = TenantResolver.by_slug(
                tenant_slug.strip()
            )

        except TenantResolutionError as exc:
            return JsonResponse(
                {
                    "detail": str(exc),
                    "code": "tenant_not_found",
                },
                status=404,
            )

        token = TenantContext.set(tenant)

        try:
            SchemaManager.activate_for_tenant(
                tenant
            )

            request.tenant = tenant

            return self.get_response(request)

        finally:
            SchemaManager.reset()
            TenantContext.clear(token)
