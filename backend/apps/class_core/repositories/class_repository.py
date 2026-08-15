from typing import Optional

from apps.class_core.models import SchoolClass


class SchoolClassRepository:
    """
    Repository responsible for SchoolClass persistence
    and common SchoolClass queries.
    """

    @staticmethod
    def create(**kwargs) -> SchoolClass:
        return SchoolClass.objects.create(**kwargs)

    @staticmethod
    def get(pk) -> SchoolClass:
        return SchoolClass.objects.get(pk=pk)

    @staticmethod
    def get_by_code(
        school,
        academic_session,
        code: str,
    ) -> Optional[SchoolClass]:
        return (
            SchoolClass.objects
            .filter(
                school=school,
                academic_session=academic_session,
                code=code,
            )
            .first()
        )

    @staticmethod
    def get_by_name(
        school,
        academic_session,
        name: str,
        section: str = "",
    ) -> Optional[SchoolClass]:
        return (
            SchoolClass.objects
            .filter(
                school=school,
                academic_session=academic_session,
                name=name,
                section=section,
            )
            .first()
        )

    @staticmethod
    def exists(
        school,
        academic_session,
        code: str,
    ) -> bool:
        return SchoolClass.objects.filter(
            school=school,
            academic_session=academic_session,
            code=code,
        ).exists()

    @staticmethod
    def list_by_school(
        school,
        academic_session=None,
    ):
        queryset = (
            SchoolClass.objects
            .filter(school=school)
            .select_related(
                "tenant",
                "organization",
                "school",
                "campus",
                "academic_session",
            )
        )

        if academic_session is not None:
            queryset = queryset.filter(
                academic_session=academic_session
            )

        return queryset.order_by("name", "section")

    @staticmethod
    def list_active(
        school,
        academic_session=None,
    ):
        queryset = (
            SchoolClass.objects
            .filter(
                school=school,
                status=SchoolClass.Status.ACTIVE,
            )
            .select_related(
                "tenant",
                "organization",
                "school",
                "campus",
                "academic_session",
            )
        )

        if academic_session is not None:
            queryset = queryset.filter(
                academic_session=academic_session
            )

        return queryset.order_by("name", "section")

    @staticmethod
    def save(school_class: SchoolClass) -> SchoolClass:
        school_class.save()
        return school_class
