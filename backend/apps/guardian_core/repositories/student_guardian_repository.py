from typing import Optional

from apps.guardian_core.models import StudentGuardian


class StudentGuardianRepository:
    """
    Repository responsible for StudentGuardian persistence
    and relationship queries.
    """

    @staticmethod
    def create(**kwargs) -> StudentGuardian:
        return StudentGuardian.objects.create(**kwargs)

    @staticmethod
    def get(pk) -> StudentGuardian:
        return StudentGuardian.objects.get(pk=pk)

    @staticmethod
    def get_link(
        student,
        guardian,
    ) -> Optional[StudentGuardian]:
        return (
            StudentGuardian.objects
            .filter(
                student=student,
                guardian=guardian,
            )
            .first()
        )

    @staticmethod
    def exists(
        student,
        guardian,
    ) -> bool:
        return StudentGuardian.objects.filter(
            student=student,
            guardian=guardian,
        ).exists()

    @staticmethod
    def list_by_student(student):
        return (
            StudentGuardian.objects
            .filter(student=student)
            .select_related("guardian")
            .order_by(
                "-is_primary",
                "created_at",
            )
        )

    @staticmethod
    def list_by_guardian(guardian):
        return (
            StudentGuardian.objects
            .filter(guardian=guardian)
            .select_related(
                "student",
                "student__school",
                "student__campus",
            )
            .order_by(
                "student__last_name",
                "student__first_name",
            )
        )

    @staticmethod
    def save(
        link: StudentGuardian,
    ) -> StudentGuardian:
        link.save()
        return link

    @staticmethod
    def delete(link: StudentGuardian):
        link.delete()
