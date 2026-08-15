from typing import Optional

from apps.student_core.models import Student


class StudentRepository:
    """
    Repository responsible for Student persistence
    and common Student queries.
    """

    @staticmethod
    def create(**kwargs) -> Student:
        return Student.objects.create(**kwargs)

    @staticmethod
    def get(pk) -> Student:
        return Student.objects.get(pk=pk)

    @staticmethod
    def get_by_admission_number(
        school,
        admission_number: str,
    ) -> Optional[Student]:
        return (
            Student.objects
            .filter(
                school=school,
                admission_number=admission_number,
            )
            .first()
        )

    @staticmethod
    def exists(
        school,
        admission_number: str,
    ) -> bool:
        return Student.objects.filter(
            school=school,
            admission_number=admission_number,
        ).exists()

    @staticmethod
    def list_by_school(school):
        return (
            Student.objects
            .filter(school=school)
            .select_related("school", "campus")
            .order_by("last_name", "first_name")
        )

    @staticmethod
    def list_active_by_school(school):
        return (
            Student.objects
            .filter(
                school=school,
                status=Student.Status.ACTIVE,
            )
            .select_related("school", "campus")
            .order_by("last_name", "first_name")
        )

    @staticmethod
    def save(student: Student) -> Student:
        student.save()
        return student
