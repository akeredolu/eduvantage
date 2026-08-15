from typing import Optional

from apps.enrollment_core.models import Enrollment


class EnrollmentRepository:
    """
    Repository responsible for Enrollment persistence
    and common Enrollment queries.
    """

    @staticmethod
    def create(**kwargs) -> Enrollment:
        return Enrollment.objects.create(**kwargs)

    @staticmethod
    def get(pk) -> Enrollment:
        return Enrollment.objects.get(pk=pk)

    @staticmethod
    def get_by_student_session(
        student,
        academic_session,
    ) -> Optional[Enrollment]:
        return (
            Enrollment.objects
            .filter(
                student=student,
                academic_session=academic_session,
            )
            .select_related(
                "student",
                "school",
                "campus",
                "academic_session",
                "school_class",
            )
            .first()
        )

    @staticmethod
    def exists(
        school,
        student,
        academic_session,
    ) -> bool:
        return Enrollment.objects.filter(
            school=school,
            student=student,
            academic_session=academic_session,
        ).exists()

    @staticmethod
    def list_by_school(school):
        return (
            Enrollment.objects
            .filter(school=school)
            .select_related(
                "student",
                "school",
                "campus",
                "academic_session",
                "school_class",
            )
            .order_by(
                "student__last_name",
                "student__first_name",
            )
        )

    @staticmethod
    def list_active_by_school(school):
        return (
            Enrollment.objects
            .filter(
                school=school,
                status=Enrollment.Status.ACTIVE,
            )
            .select_related(
                "student",
                "school",
                "campus",
                "academic_session",
                "school_class",
            )
            .order_by(
                "student__last_name",
                "student__first_name",
            )
        )

    @staticmethod
    def list_by_class(school_class):
        return (
            Enrollment.objects
            .filter(school_class=school_class)
            .select_related(
                "student",
                "school",
                "campus",
                "academic_session",
                "school_class",
            )
            .order_by(
                "student__last_name",
                "student__first_name",
            )
        )

    @staticmethod
    def save(enrollment: Enrollment) -> Enrollment:
        enrollment.save()
        return enrollment
