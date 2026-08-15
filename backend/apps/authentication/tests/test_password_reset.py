from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from apps.authentication.services import authenticate_user
from apps.authentication.tokens import PasswordResetToken

User = get_user_model()


class PasswordResetTests(TestCase):
    def setUp(self):
        """
        Set up an active test user and a valid reset token.
        """
        self.user = User.objects.create_user(
            email="john@example.com",
            password="OldSecurePassword123!",
        )
        self.valid_reset_token = PasswordResetToken.generate(
            user=self.user,
        )

    # --------------------------------------------------------------------------
    # 1 & 2: Forgot Password Request (User Enumeration Protection)
    # --------------------------------------------------------------------------

    def test_valid_email_submission_returns_generic_success_response(self):
        """
        Valid email submission returns a generic success response.
        """
        url = reverse("authentication:forgot_password")
        response = self.client.post(
            url,
            data={"email": self.user.email},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "If an account with that email exists",
            response.content.decode(),
        )

    def test_unknown_email_returns_same_generic_success_response(self):
        """
        Unknown email returns the exact same generic response without leaking status.
        """
        url = reverse("authentication:forgot_password")
        response = self.client.post(
            url,
            data={"email": "nonexistent@example.com"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "If an account with that email exists",
            response.content.decode(),
        )

    # --------------------------------------------------------------------------
    # 3, 4, 5: Token Verification Edge Cases
    # --------------------------------------------------------------------------

    def test_valid_token_allows_password_reset_page_access(self):
        """
        Valid token permits GET access to the reset password form.
        """
        url = reverse(
            "authentication:reset_password",
            kwargs={"token": self.valid_reset_token},
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)

    def test_expired_token_is_rejected(self):
        """
        Expired tokens fail verification and redirect with an error message.
        """
        url = reverse(
            "authentication:reset_password",
            kwargs={"token": self.valid_reset_token},
        )

        with patch.object(
            PasswordResetToken,
            "verify",
            side_effect=ValidationError("Invalid token."),
        ):
            response = self.client.get(url, follow=True)

            self.assertEqual(response.status_code, 200)
            self.assertIn(
                "The password reset link is invalid or has expired.",
                response.content.decode(),
            )

    def test_tampered_token_is_rejected(self):
        """
        Tampered token strings are immediately rejected.
        """
        tampered_token = "invalid.token.string"
        url = reverse(
            "authentication:reset_password",
            kwargs={"token": tampered_token},
        )

        response = self.client.get(url, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "The password reset link is invalid or has expired.",
            response.content.decode(),
        )

    # --------------------------------------------------------------------------
    # 6 & 7: Form & Complexity Validation
    # --------------------------------------------------------------------------

    def test_mismatched_passwords_are_rejected(self):
        """
        Form rejects submissions where new password and confirmation do not match.
        """
        url = reverse(
            "authentication:reset_password",
            kwargs={"token": self.valid_reset_token},
        )

        response = self.client.post(
            url,
            data={
                "password": "NewSecurePassword123!",
                "confirm_password": "DifferentPassword123!",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "Passwords do not match.",
            response.content.decode(),
        )

    def test_password_validators_reject_weak_passwords(self):
        """
        Weak password violates password validation rules.
        """
        url = reverse(
            "authentication:reset_password",
            kwargs={"token": self.valid_reset_token},
        )

        response = self.client.post(
            url,
            data={
                "password": "123",
                "confirm_password": "123",
            },
        )

        self.assertEqual(response.status_code, 200)

    # --------------------------------------------------------------------------
    # 8, 9, 10: Successful Reset & Credential Verification
    # --------------------------------------------------------------------------

    def test_successful_reset_changes_password_and_updates_authentication(self):
        """
        Successful reset updates hash, revokes old password, and authenticates new one.
        """
        url = reverse(
            "authentication:reset_password",
            kwargs={"token": self.valid_reset_token},
        )

        new_password = "BrandNewPassword2026!"

        response = self.client.post(
            url,
            data={
                "password": new_password,
                "confirm_password": new_password,
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)

        # Old password no longer authenticates
        with self.assertRaises(ValidationError):
            authenticate_user(
                request=None,
                email=self.user.email,
                password="OldSecurePassword123!",
            )

        # New password authenticates successfully
        authenticated_user = authenticate_user(
            request=None,
            email=self.user.email,
            password=new_password,
        )

        self.assertEqual(authenticated_user, self.user)
