# apps/authentication/models.py

import uuid
from django.conf import settings
from django.db import models
from django.utils import timezone
from apps.shared.base_models import TimeStampedModel


class UserSessionQuerySet(models.QuerySet):
    """
    Custom QuerySet for UserSession enabling chainable domain queries.
    """

    def active(self):
        return self.filter(is_active=True, expires_at__gt=timezone.now())

    def inactive(self):
        return self.filter(
            models.Q(is_active=False) | models.Q(expires_at__lte=timezone.now())
        )

    def expired(self):
        return self.filter(expires_at__lte=timezone.now())

    def current(self):
        return self.filter(is_current=True)

    def for_user(self, user):
        return self.filter(user=user)

    def for_tenant(self, tenant):
        return self.filter(tenant=tenant)


class UserSessionManager(models.Manager):
    """
    Custom Manager providing expressive read methods for UserSession.
    """

    def get_queryset(self):
        return UserSessionQuerySet(self.model, using=self._db)

    def active(self):
        return self.get_queryset().active()

    def inactive(self):
        return self.get_queryset().inactive()

    def expired(self):
        return self.get_queryset().expired()

    def current(self):
        return self.get_queryset().current()

    def for_user(self, user):
        return self.get_queryset().for_user(user)

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)


class UserSession(TimeStampedModel):
    """
    Registry for tracking active user sessions across devices, browsers, and IP addresses.
    Complements Django's built-in session storage with auditable metadata and remote management.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sessions",
    )

    tenant = models.ForeignKey(
        "platform_core.Tenant",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="user_sessions",
    )

    session_key = models.CharField(
        max_length=128,
        unique=True,
        db_index=True,
    )

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
    )

    user_agent = models.TextField(
        blank=True,
    )

    browser = models.CharField(
        max_length=100,
        blank=True,
    )

    browser_version = models.CharField(
        max_length=50,
        blank=True,
    )

    operating_system = models.CharField(
        max_length=100,
        blank=True,
    )

    device_type = models.CharField(
        max_length=50,
        blank=True,
    )

    device_name = models.CharField(
        max_length=150,
        blank=True,
    )

    remember_me = models.BooleanField(
        default=False,
    )

    is_current = models.BooleanField(
        default=False,
    )

    is_active = models.BooleanField(
        default=True,
    )

    last_activity = models.DateTimeField(
        default=timezone.now,
    )

    expires_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    logged_out_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    ended_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    objects = UserSessionManager()

    class Meta:
        db_table = "user_sessions"
        ordering = [
            "-last_activity",
        ]
        indexes = [
            models.Index(
                fields=[
                    "user",
                    "is_active",
                ]
            ),
            models.Index(
                fields=[
                    "tenant",
                    "is_active",
                ]
            ),
            models.Index(
                fields=[
                    "session_key",
                ]
            ),
        ]

    def __str__(self):
        return f"{self.user.email} ({self.session_key})"
