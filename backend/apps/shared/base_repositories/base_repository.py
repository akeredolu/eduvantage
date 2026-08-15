from typing import Generic, TypeVar

from django.db import models

ModelType = TypeVar(
    "ModelType",
    bound=models.Model,
)


class BaseRepository(Generic[ModelType]):
    """
    Base repository for all repositories.
    """

    model: type[ModelType] = None

    @classmethod
    def get_queryset(cls):
        return cls.model.objects.all()

    @classmethod
    def all(cls):
        return cls.get_queryset()

    @classmethod
    def count(cls):
        return cls.get_queryset().count()

    @classmethod
    def exists(cls, **filters):
        return cls.get_queryset().filter(
            **filters
        ).exists()

    @classmethod
    def get(cls, **filters):
        return cls.get_queryset().get(
            **filters
        )

    @classmethod
    def filter(cls, **filters):
        return cls.get_queryset().filter(
            **filters
        )

    @classmethod
    def create(cls, **data):
        return cls.model.objects.create(
            **data
        )
