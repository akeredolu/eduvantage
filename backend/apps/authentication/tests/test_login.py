from django.test import TestCase, RequestFactory
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from apps.authentication.services.login_service import authenticate_user

User = get_user_model()


class LoginTestCase(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

        self.active_user = User.objects.create_user(
            email="active@example.com",
            password="SecurePassword123!",
            is_active=True
        )

        self.inactive_user = User.objects.create_user(
            email="inactive@example.com",
            password="SecurePassword123!",
            is_active=False
        )

    def test_active_user_login_success(self):
        request = self.factory.post('/login/')
        user = authenticate_user(
            email="active@example.com", 
            password="SecurePassword123!", 
            request=request
        )
        self.assertEqual(user, self.active_user)

    def test_inactive_user_login_blocked(self):
        request = self.factory.post('/login/')
        with self.assertRaises(ValidationError) as ctx:
            authenticate_user(
                email="inactive@example.com", 
                password="SecurePassword123!", 
                request=request
            )
        
        self.assertIn("This account is inactive.", str(ctx.exception))

    def test_invalid_credentials(self):
        request = self.factory.post('/login/')
        with self.assertRaises(ValidationError) as ctx:
            authenticate_user(
                email="active@example.com", 
                password="WrongPassword123!", 
                request=request
            )
        
        self.assertIn("Invalid email or password.", str(ctx.exception))