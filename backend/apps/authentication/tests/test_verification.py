# apps/authentication/tests/test_verification.py

from unittest.mock import patch
from django.test import TestCase
from django.contrib.auth import get_user_model

# Import from the actual service module path
from apps.authentication.tokens import EmailVerificationToken
from apps.authentication.services.verification_service import EmailVerificationService

User = get_user_model()


class EmailVerificationTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="testuser@example.com",
            password="Password123!",
            is_active=True
        )

    @patch("apps.authentication.services.verification_service.send_email_verification")
    def test_request_email_verification_generates_valid_token(self, mock_send_email):
        mock_send_email.return_value = True

        token = EmailVerificationService.send_verification_email(self.user)

        self.assertIsNotNone(token)
        mock_send_email.assert_called_once()

    @patch("apps.authentication.services.verification_service.send_email_verification")
    def test_resend_verification_email(self, mock_send_email):
        mock_send_email.return_value = True

        result = EmailVerificationService.resend_verification_email(self.user.email)

        self.assertTrue(result)
        mock_send_email.assert_called_once()

    def test_verify_email_with_invalid_token(self):
        is_verified = EmailVerificationService.verify_email(
            user=self.user, 
            token="invalid-or-expired-token-123"
        )
        self.assertFalse(is_verified)