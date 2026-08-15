from typing import Optional

from apps.admission_core.models import AdmissionApplication


class AdmissionApplicationRepository:
    """
    Repository responsible for AdmissionApplication persistence
    and common AdmissionApplication queries.
    """

    @staticmethod
    def create(**kwargs) -> AdmissionApplication:
        return AdmissionApplication.objects.create(**kwargs)

    @staticmethod
    def get(pk) -> AdmissionApplication:
        return AdmissionApplication.objects.get(pk=pk)

    @staticmethod
    def get_by_application_number(
        school,
        application_number: str,
    ) -> Optional[AdmissionApplication]:
        return (
            AdmissionApplication.objects
            .filter(
                school=school,
                application_number=application_number,
            )
            .first()
        )

    @staticmethod
    def exists(
        school,
        application_number: str,
    ) -> bool:
        return AdmissionApplication.objects.filter(
            school=school,
            application_number=application_number,
        ).exists()

    @staticmethod
    def list_by_school(school):
        return (
            AdmissionApplication.objects
            .filter(school=school)
            .select_related(
                "tenant",
                "organization",
                "school",
                "campus",
                "reviewed_by",
            )
            .order_by(
                "-application_date",
                "-created_at",
            )
        )

    @staticmethod
    def list_by_status(
        school,
        status,
    ):
        return (
            AdmissionApplication.objects
            .filter(
                school=school,
                status=status,
            )
            .select_related(
                "tenant",
                "organization",
                "school",
                "campus",
                "reviewed_by",
            )
            .order_by(
                "-application_date",
                "-created_at",
            )
        )

    @staticmethod
    def save(
        application: AdmissionApplication,
    ) -> AdmissionApplication:
        application.save()
        return application
