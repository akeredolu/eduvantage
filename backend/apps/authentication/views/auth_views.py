from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View

from apps.authentication.forms import (
    ForgotPasswordForm,
    LoginForm,
    ResetPasswordForm,
)
from apps.authentication.services.audit_service import log_login_failure
from apps.authentication.services.login_service import login_user
from apps.authentication.services.password_service import (
    request_password_reset,
    resend_verification_email,
    reset_password,
    verify_email,
)
from apps.authentication.services.session_service import logout_user
from apps.authentication.services.tenant_authentication_service import (
    TenantAuthenticationService,
)
from apps.authentication.tokens import PasswordResetToken
from apps.authentication.utils import current_tenant

# Fallbacks for configured redirect targets
LOGIN_REDIRECT_URL = getattr(settings, "LOGIN_REDIRECT_URL", "dashboard")
LOGOUT_REDIRECT_URL = getattr(settings, "LOGOUT_REDIRECT_URL", "authentication:login")


# ==============================================================================
# Authentication Views (Function-Based)
# ==============================================================================

def login_view(request):
    """
    Tenant-aware login view handling authentication across active tenant context.
    """
    if request.user.is_authenticated:
        return redirect(LOGIN_REDIRECT_URL)

    tenant = current_tenant()
    form = LoginForm(request=request, data=request.POST or None)

    if request.method == "POST":
        if form.is_valid():
            # Extract normalized values validated by LoginForm
            email = form.cleaned_data["email"]
            password = form.cleaned_data["password"]
            remember_me = form.cleaned_data.get("remember_me", False)

            # Authenticate via TenantAuthenticationService
            user = TenantAuthenticationService.authenticate(
                request=request,
                tenant=tenant,
                email=email,
                password=password,
            )

            if user:
                login_user(
                    request=request,
                    user=user,
                    tenant=tenant,
                    remember_me=remember_me,
                )

                messages.success(request, "Welcome back.")

                next_url = request.GET.get("next") or request.POST.get("next")
                if next_url and url_has_allowed_host_and_scheme(
                    next_url,
                    allowed_hosts={request.get_host()},
                ):
                    return redirect(next_url)

                return redirect(LOGIN_REDIRECT_URL)

            # Fallback for tenant-level authentication rejections
            log_login_failure(email=email, request=request)
            messages.error(
                request, "Invalid email or password for this organization."
            )

        else:
            email = request.POST.get("email")
            if email:
                log_login_failure(
                    email=email.lower().strip(), request=request
                )
            messages.error(request, "Invalid email or password.")

    return render(
        request,
        "authentication/login.html",
        {
            "form": form,
            "tenant": tenant,
        },
    )


@login_required
def logout_view(request):
    """
    Deactivates active session in DB and flushes Django auth session.
    """
    logout_user(request=request)
    messages.success(request, "You have been logged out.")
    return redirect(LOGOUT_REDIRECT_URL)


# ==============================================================================
# Password Reset & Email Verification Views (Class-Based)
# ==============================================================================

class ForgotPasswordView(View):
    """
    Handles request for password reset.
    """

    template_name = "authentication/forgot_password.html"

    def get(self, request):
        return render(
            request,
            self.template_name,
            {"form": ForgotPasswordForm()},
        )

    def post(self, request):
        form = ForgotPasswordForm(request.POST)

        if form.is_valid():
            request_password_reset(
                email=form.cleaned_data["email"],
            )

            messages.success(
                request,
                "If an account with that email exists, we have sent instructions to reset your password.",
            )
            return render(
                request,
                self.template_name,
                {"form": ForgotPasswordForm()},
            )

        return render(
            request,
            self.template_name,
            {"form": form},
        )


class ResetPasswordView(View):
    """
    Handles verifying reset token and setting a new password.
    """

    template_name = "authentication/reset_password.html"

    def get(self, request, token):
        try:
            PasswordResetToken.verify(token)
        except ValidationError:
            messages.error(
                request,
                "The password reset link is invalid or has expired.",
            )
            return redirect("authentication:forgot_password")

        return render(
            request,
            self.template_name,
            {
                "form": ResetPasswordForm(),
                "token": token,
            },
        )

    def post(self, request, token):
        try:
            PasswordResetToken.verify(token)
        except ValidationError:
            messages.error(
                request,
                "The password reset link is invalid or has expired.",
            )
            return redirect("authentication:forgot_password")

        form = ResetPasswordForm(request.POST)

        if form.is_valid():
            try:
                reset_password(
                    token=token,
                    password=form.cleaned_data["password"],
                )
                messages.success(
                    request,
                    "Your password has been reset successfully. You can now log in.",
                )
                return redirect(LOGOUT_REDIRECT_URL)
            except ValidationError as exc:
                form.add_error(None, exc)

        return render(
            request,
            self.template_name,
            {
                "form": form,
                "token": token,
            },
        )


class VerifyEmailView(View):
    """
    Handles email verification links.
    """

    template_name = "authentication/verify_email.html"

    def get(self, request, token):
        try:
            user = verify_email(token=token)
            messages.success(
                request, "Email verified successfully! You can now log in."
            )
            return redirect("authentication:login")
        except ValidationError as e:
            messages.error(request, e.message)
            
            return render(request, "authentication/login.html", {"errors": e.messages}, status=200)


class ResendVerificationView(View):
    """
    Handles resending verification email.
    """

    template_name = "authentication/resend_verification.html"

    def get(self, request):
        return render(request, self.template_name)

    def post(self, request):
        email = request.POST.get("email", "").strip()

        if email:
            resend_verification_email(email=email)

        messages.info(
            request,
            "If an account exists with that email, a verification link has been sent.",
        )
        return redirect("authentication:login")
