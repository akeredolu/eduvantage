from django.urls import path

from apps.authentication.views import (
    ForgotPasswordView,
    RealtimePresenceMetricsAPIView,
    ResendVerificationView,
    ResetPasswordView,
    VerifyEmailView,
    login_view,
    logout_view,
)

app_name = "authentication"

urlpatterns = [
    # Authentication Routes (FBVs)
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),
    
    # Password Reset & Verification Routes (CBVs)
    path("forgot-password/", ForgotPasswordView.as_view(), name="forgot_password"),
    path("reset-password/<str:token>/", ResetPasswordView.as_view(), name="reset_password"),
    path("verify-email/<str:token>/", VerifyEmailView.as_view(), name="verify_email"),
    path("resend-verification/", ResendVerificationView.as_view(), name="resend_verification"),
    
    # Session Metrics Routing
    path("presence/metrics/", RealtimePresenceMetricsAPIView.as_view(), name="realtime-presence-metrics"),
]