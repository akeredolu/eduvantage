from django.db import transaction
from django.utils import timezone

from apps.student_core.models import Student
from apps.student_core.repositories import StudentRepository


class StudentService:
    """
    Business logic for Student management.
    """

    @staticmethod
    @transaction.atomic
    def create_student(
        *,
        school,
        admission_number,
        first_name,
        last_name,
        campus=None,
        **extra_fields,
    ):
        """
        Create a student within a school.

        Admission numbers must be unique per school.
        """

        if StudentRepository.exists(
            school,
            admission_number,
        ):
            raise ValueError(
                "A student with this admission number "
                "already exists in this school."
            )

        return StudentRepository.create(
            school=school,
            campus=campus,
            admission_number=admission_number,
            first_name=first_name,
            last_name=last_name,
            **extra_fields,
        )

    @staticmethod
    @transaction.atomic
    def update_student(
        student,
        **changes,
    ):
        """
        Update student information.
        """

        for field, value in changes.items():
            setattr(student, field, value)

        return StudentRepository.save(student)

    @staticmethod
    @transaction.atomic
    def activate(student):
        """
        Activate a student.
        """

        student.status = Student.Status.ACTIVE
        student.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )

        return student

    @staticmethod
    @transaction.atomic
    def deactivate(student):
        """
        Suspend a student.
        """

        student.status = Student.Status.SUSPENDED
        student.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )

        return student

    @staticmethod
    @transaction.atomic
    def withdraw(student):
        """
        Withdraw a student and record the withdrawal date.
        """

        student.status = Student.Status.WITHDRAWN
        student.withdrawal_date = timezone.now().date()

        student.save(
            update_fields=[
                "status",
                "withdrawal_date",
                "updated_at",
            ]
        )

        return student
