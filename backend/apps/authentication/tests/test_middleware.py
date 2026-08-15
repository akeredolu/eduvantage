# apps/authentication/tests/test_middleware.py

from datetime import timedelta
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase
from django.utils import timezone

from apps.authentication.middleware.session_activity import SessionActivityMiddleware
from apps.authentication.models import UserSession
from apps.platform_core.models import Tenant

User = get_user_model()


class SessionActivityMiddlewareTestCase(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.tenant = Tenant.objects.create(name="School Main", slug="school-main", schema_name="tenant_main")
        self.user = User.objects.create_user(email="teacher@eduvantage.com", password="SecurePassword123!")

        self.session = UserSession.objects.create(
            user=self.user,
            tenant=self.tenant,
            session_key="active_sess_abc123",
            ip_address="192.168.1.50",
            is_active=True,
            last_activity=timezone.now() - timedelta(minutes=10),
        )

    def test_middleware_updates_activity_on_request(self):
        request = self.factory.get("/dashboard/")
        request.user = self.user

        class DummySession(dict):
            session_key = "active_sess_abc123"

        request.session = DummySession()

        middleware = SessionActivityMiddleware(lambda req: getattr(req, "_response", None) or "OK")
        
        initial_activity = self.session.last_activity
        middleware(request)

        self.session.refresh_from_db()
        self.assertGreater(self.session.last_activity, initial_activity)

    def test_middleware_throttles_updates_within_60_seconds(self):
        request = self.factory.get("/dashboard/")
        request.user = self.user

        class DummySession(dict):
            session_key = "active_sess_abc123"

        request.session = DummySession()
        middleware = SessionActivityMiddleware(lambda req: "OK")

        # First request updates timestamp
        middleware(request)
        self.session.refresh_from_db()
        first_update_time = self.session.last_activity

        # Rapid second request within 10 seconds should be skipped by throttle
        future_10s = first_update_time + timedelta(seconds=10)
        with patch("django.utils.timezone.now", return_value=future_10s):
            middleware(request)

        self.session.refresh_from_db()
        self.assertEqual(self.session.last_activity, first_update_time)
