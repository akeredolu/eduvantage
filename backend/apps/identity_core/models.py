import uuid

from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models

from apps.shared.base_models import (
    SoftDeleteModel,
    TimeStampedModel,
)
from .managers import UserManager


class User(
    AbstractBaseUser,
    PermissionsMixin,
    SoftDeleteModel,
    TimeStampedModel,
):
    """
    Core EduVantage platform identity.

    This model represents an authenticated user account.
    Domain-specific roles and profiles are introduced in
    later platform series.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    email = models.EmailField(
        unique=True,
        db_index=True,
    )

    first_name = models.CharField(
        max_length=150,
        blank=True,
    )

    last_name = models.CharField(
        max_length=150,
        blank=True,
    )

    is_active = models.BooleanField(
        default=True,
    )

    is_staff = models.BooleanField(
        default=False,
    )

    # Email Verification Fields
    is_email_verified = models.BooleanField(
        default=False,
    )

    email_verified_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    date_joined = models.DateTimeField(
        auto_now_add=True,
    )

    objects = UserManager()

    USERNAME_FIELD = "email"

    REQUIRED_FIELDS = []

    class Meta:
        db_table = "users"
        ordering = ["email"]

    def __str__(self):
        return self.email