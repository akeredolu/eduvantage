# apps/authentication/middleware/request_context.py

from apps.authentication.context import RequestContext
from apps.tenant_core.selectors import (
    MembershipSelector,
    PermissionSelector,
)
# apps/authentication/middleware/request_context.py
from apps.authentication.utils import set_current_tenant

class RequestContextMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Resolve your tenant object (e.g. from request or domain)
        tenant = getattr(request, 'tenant', None)
        
        # Set tenant in ContextVar
        token = set_current_tenant(tenant)
        
        try:
            response = self.get_response(request)
        finally:
            # Clean up context after request completes
            set_current_tenant(None)

        return response