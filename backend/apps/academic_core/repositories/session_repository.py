from typing import Optional

from apps.academic_core.models import AcademicSession


class AcademicSessionRepository:
    """
    Repository responsible for AcademicSession persistence
    and common AcademicSession queries.
    """

    @staticmethod
    def create(**kwargs) -> AcademicSession:
        return AcademicSession.objects.create(**kwargs)

    @staticmethod
    def get(pk) -> AcademicSession:
        return AcademicSession.objects.get(pk=pk)

    @staticmethod
    def get_by_code(
        school,
        code: str,
    ) -> Optional[AcademicSession]:
        return (
            AcademicSession.objects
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
    ) -> Optional[AcademicSession]:
        return (
            AcademicSession.objects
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
        return AcademicSession.objects.filter(
            school=school,
            code=code,
        ).exists()

    @staticmethod
    def list_by_school(school):
        return (
            AcademicSession.objects
            .filter(school=school)
            .select_related(
                "tenant",
                "organization",
                "school",
                "campus",
                "academic_year",
            )
            .order_by("-start_date")
        )

    @staticmethod
    def list_active_by_school(school):
        return (
            AcademicSession.objects
            .filter(
                school=school,
                status=AcademicSession.Status.ACTIVE,
            )
            .select_related(
                "tenant",
                "organization",
                "school",
                "campus",
                "academic_year",
            )
            .order_by("-start_date")
        )

    @staticmethod
    def list_by_academic_year(academic_year):
        return (
            AcademicSession.objects
            .filter(academic_year=academic_year)
            .select_related(
                "tenant",
                "organization",
                "school",
                "campus",
                "academic_year",
            )
            .order_by("-start_date")
        )

    @staticmethod
    def save(session: AcademicSession) -> AcademicSession:
        session.save()
        return session
