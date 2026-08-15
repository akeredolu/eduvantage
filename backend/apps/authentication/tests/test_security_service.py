# apps/authentication/tests/test_security_service.py

from django.core.cache import cache
from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase
from django.core.exceptions import ValidationError  # Changed from rest_framework to match login_service.py

from apps.authentication.services.login_service import process_login
from apps.authentication.services.security_service import SecurityService

User = get_user_model()


class LoginThrottlingTestCase(TestCase):
    def setUp(self):
        cache.clear()
        self.factory = RequestFactory()
        self.email = "teacher@eduvantage.com"
        self.password = "CorrectPassword123!"
        
        # Build test user ensuring required properties for validate_login_context are met
        self.user = User.objects.create_user(
            #username="teacher",
            email=self.email, 
            password=self.password,
            is_email_verified=True  # Bypasses the email verification validation block
        )

    def test_failed_attempts_increment_cache(self):
        self.assertEqual(SecurityService.attempts(self.email), 0)

        SecurityService.register_failure(self.email)
        self.assertEqual(SecurityService.attempts(self.email), 1)

        SecurityService.register_failure(self.email)
        self.assertEqual(SecurityService.attempts(self.email), 2)

    def test_successful_login_clears_failed_attempts(self):
        SecurityService.register_failure(self.email)
        SecurityService.register_failure(self.email)
        self.assertEqual(SecurityService.attempts(self.email), 2)

        request = self.factory.post("/api/v1/auth/login/")
        
        # Inject standard Django mock session middleware required by the login service framework
        from django.contrib.sessions.middleware import SessionMiddleware
        middleware = SessionMiddleware(lambda req: None)
        middleware.process_request(request)

        # Call the functional service layer orchestration pipeline
        process_login(request=request, email=self.email, password=self.password)

        self.assertEqual(SecurityService.attempts(self.email), 0)

    def test_account_locks_after_max_failed_attempts(self):
        request = self.factory.post("/api/v1/auth/login/")
        
        # Inject mock session middleware context
        from django.contrib.sessions.middleware import SessionMiddleware
        middleware = SessionMiddleware(lambda req: None)
        middleware.process_request(request)

        # Fail 4 times
        for _ in range(4):
            with self.assertRaises(ValidationError) as ctx:
                process_login(request=request, email=self.email, password="WrongPassword")
            self.assertIn("Invalid email or password", str(ctx.exception))

        # 5th failure triggers lockout bounds
        with self.assertRaises(ValidationError) as ctx:
            process_login(request=request, email=self.email, password="WrongPassword")
        self.assertIn("Too many failed login attempts", str(ctx.exception))

        # Subsequent attempts are blocked outright before executing credentials authentication
        self.assertTrue(SecurityService.is_locked(self.email))
        with self.assertRaises(ValidationError) as ctx:
            process_login(request=request, email=self.email, password=self.password)
        self.assertIn("Too many failed login attempts", str(ctx.exception))

