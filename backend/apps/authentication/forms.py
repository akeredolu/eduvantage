# apps/authentication/forms.py

from django import forms
from django.contrib.auth import authenticate


class LoginForm(forms.Form):
    """
    Enterprise login form acting as the gatekeeper for authentication.
    Handles data normalization, validation, credential authentication, 
    and account status checks before handing control to view services.
    """

    email = forms.EmailField(
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
                "placeholder": "Email address",
                "autocomplete": "email",
                "autofocus": True,
            }
        )
    )

    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Password",
                "autocomplete": "current-password",
            }
        )
    )

    remember_me = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(
            attrs={
                "class": "form-check-input",
            }
        ),
    )

    def __init__(self, request=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.request = request
        self.user = None

    def clean_email(self):
        """Normalizes email to lowercase and strips trailing whitespace."""
        email = self.cleaned_data.get("email", "")
        return email.lower().strip()

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        password = cleaned_data.get("password")

        if not email or not password:
            return cleaned_data

        # Authenticate via Django backends using request context
        user = authenticate(
            self.request,
            email=email,
            password=password,
        )

        if user is None:
            raise forms.ValidationError(
                "Invalid email or password.",
                code="invalid_login",
            )

        if not user.is_active:
            raise forms.ValidationError(
                "This account is inactive.",
                code="inactive_account",
            )

        self.user = user
        return cleaned_data

    def get_user(self):
        """Returns the authenticated user instance after successful form validation."""
        return self.user


class ForgotPasswordForm(forms.Form):

    email = forms.EmailField(
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
                "placeholder": "Email address",
                "autocomplete": "email",
            }
        )
    )

    def clean_email(self):
        """Normalizes email to lowercase and strips trailing whitespace."""
        email = self.cleaned_data.get("email", "")
        return email.lower().strip()


class ResetPasswordForm(forms.Form):

    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "New password",
                "autocomplete": "new-password",
            }
        )
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Confirm new password",
                "autocomplete": "new-password",
            }
        )
    )

    def clean(self):
        cleaned = super().clean()

        p1 = cleaned.get("password")
        p2 = cleaned.get("confirm_password")

        if p1 and p2 and p1 != p2:
            raise forms.ValidationError(
                "Passwords do not match.",
                code="password_mismatch",
            )

        return cleaned