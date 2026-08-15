# apps/authentication/tests/test_tenant_authentication.py

from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase

from apps.authentication.services.tenant_authentication_service import (
    TenantAuthenticationService,
)
from apps.platform_core.models import Tenant
from apps.tenant_core.models import Role, TenantMembership

User = get_user_model()


class TenantAuthenticationServiceTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.request = self.factory.get("/auth/login/")

        # 1. Setup Tenants
        self.tenant_a = Tenant.objects.create(
            name="Alpha Academy",
            slug="alpha",
            schema_name="alpha_schema",
        )
        self.tenant_b = Tenant.objects.create(
            name="Beta Institute",
            slug="beta",
            schema_name="beta_schema",
        )

        # 2. Setup Role
        self.role_teacher = Role.objects.create(
            name="Teacher", description="Teaching staff"
        )

        # 3. Setup Users
        self.password = "SecurePassword123!"

        # User A: Member of Alpha Academy
        self.user_a = User.objects.create_user(
            email="teacher.a@alpha.edu",
            password=self.password,
            is_active=True,
        )
        self.membership_a = TenantMembership.objects.create(
            user=self.user_a,
            tenant=self.tenant_a,
            role=self.role_teacher,
            is_active=True,
        )

        # User B: Inactive membership in Alpha Academy
        self.user_inactive_member = User.objects.create_user(
            email="former.teacher@alpha.edu",
            password=self.password,
            is_active=True,
        )
        self.membership_inactive = TenantMembership.objects.create(
            user=self.user_inactive_member,
            tenant=self.tenant_a,
            role=self.role_teacher,
            is_active=False,
        )

        # User C: Member of Beta Institute only (No Alpha membership)
        self.user_b = User.objects.create_user(
            email="teacher.b@beta.edu",
            password=self.password,
            is_active=True,
        )
        self.membership_b = TenantMembership.objects.create(
            user=self.user_b,
            tenant=self.tenant_b,
            role=self.role_teacher,
            is_active=True,
        )

    def test_successful_authentication_with_valid_membership(self):
        """User with valid password and active membership in target tenant succeeds."""
        authenticated_user = TenantAuthenticationService.authenticate(
            request=self.request,
            tenant=self.tenant_a,
            email="teacher.a@alpha.edu",
            password=self.password,
        )
        self.assertIsNotNone(authenticated_user)
        self.assertEqual(authenticated_user, self.user_a)

    def test_authentication_fails_when_user_belongs_to_different_tenant(self):
        """User credentials are valid, but user has no membership in target tenant."""
        authenticated_user = TenantAuthenticationService.authenticate(
            request=self.request,
            tenant=self.tenant_a,  # Target: Alpha
            email="teacher.b@beta.edu",  # Belongs to Beta only
            password=self.password,
        )
        self.assertIsNone(authenticated_user)

    def test_authentication_fails_with_inactive_tenant_membership(self):
        """User credentials are valid, but membership in target tenant is revoked/inactive."""
        authenticated_user = TenantAuthenticationService.authenticate(
            request=self.request,
            tenant=self.tenant_a,
            email="former.teacher@alpha.edu",
            password=self.password,
        )
        self.assertIsNone(authenticated_user)

    def test_authentication_fails_with_invalid_password(self):
        """Authentication fails when password is incorrect, even with active membership."""
        authenticated_user = TenantAuthenticationService.authenticate(
            request=self.request,
            tenant=self.tenant_a,
            email="teacher.a@alpha.edu",
            password="WrongPassword123!",
        )
        self.assertIsNone(authenticated_user)

    def test_authentication_succeeds_without_tenant_context_if_tenant_is_none(self):
        """When tenant context is None (e.g. global platform admin), tenant check is bypassed."""
        authenticated_user = TenantAuthenticationService.authenticate(
            request=self.request,
            tenant=None,
            email="teacher.a@alpha.edu",
            password=self.password,
        )
        self.assertIsNotNone(authenticated_user)
        self.assertEqual(authenticated_user, self.user_a)
