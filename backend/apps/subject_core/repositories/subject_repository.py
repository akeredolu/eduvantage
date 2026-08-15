from typing import Optional

from apps.subject_core.models import Subject


class SubjectRepository:
    """
    Repository responsible for Subject persistence
    and common Subject queries.
    """

    @staticmethod
    def create(**kwargs) -> Subject:
        return Subject.objects.create(**kwargs)

    @staticmethod
    def get(pk) -> Subject:
        return Subject.objects.get(pk=pk)

    @staticmethod
    def get_by_code(
        school,
        code: str,
    ) -> Optional[Subject]:
        return (
            Subject.objects
            .filter(
                school=school,
                code=code,
            )
            .first()
        )

    @staticmethod
    def get_by_name(
        school,
        name: str,
    ) -> Optional[Subject]:
        return (
            Subject.objects
            .filter(
                school=school,
                name=name,
            )
            .first()
        )

    @staticmethod
    def exists(
        school,
        code: str,
    ) -> bool:
        return Subject.objects.filter(
            school=school,
            code=code,
        ).exists()

    @staticmethod
    def list_by_school(school):
        return (
            Subject.objects
            .filter(school=school)
            .select_related(
                "tenant",
                "organization",
                "school",
            )
            .order_by("name")
        )

    @staticmethod
    def list_active_by_school(school):
        return (
            Subject.objects
            .filter(
                school=school,
                status=Subject.Status.ACTIVE,
            )
            .select_related(
                "tenant",
                "organization",
                "school",
            )
            .order_by("name")
        )

    @staticmethod
    def save(subject: Subject) -> Subject:
        subject.save()
        return subject
