from django.test import TestCase, RequestFactory
from django.contrib.auth import get_user_model
from django.contrib.sessions.backends.db import SessionStore

from apps.authentication.models import UserSession
from apps.authentication.services.session_service import SessionService
# Import your actual Tenant model if available
# from apps.tenants.models import Tenant

User = get_user_model()


class UserSessionTestCase(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        
        # Instantiate actual model or set to None if tenant context is optional
        self.tenant_a = None 

        self.user_a = User.objects.create_user(
            email="session@example.com",
            password="Password123!"
        )

    def test_create_session_success(self):
        request = self.factory.get('/login/')
        request.META['HTTP_USER_AGENT'] = (
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
            'AppleWebKit/537.36 (KHTML, like Gecko) '
            'Chrome/140.0.0.0 Safari/537.36'
        )
        request.META['REMOTE_ADDR'] = '127.0.0.1'
        request.tenant = self.tenant_a
        request.session = SessionStore()
        request.session.create()

        session = SessionService.create_session(
            user=self.user_a, 
            request=request, 
            tenant=self.tenant_a
        )

        self.assertIsNotNone(session)
        self.assertEqual(session.user, self.user_a)
        self.assertTrue(session.is_active)

    def test_terminate_session(self):
        session = UserSession.objects.create(
            user=self.user_a,
            session_key="test_session_key_123",
            tenant=self.tenant_a,
            is_active=True
        )

        result = SessionService.terminate_session(session_id=session.id)
        session.refresh_from_db()

        self.assertTrue(result)
        self.assertFalse(session.is_active)