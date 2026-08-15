from apps.student_subject_core.models import StudentSubject
from apps.student_subject_core.services.student_subject_service import (
    StudentSubjectService,
)


class StudentSubjectApplication:
    """
    Application boundary for StudentSubject use cases.

    This layer coordinates application-level operations
    while delegating business rules to the domain service.
    """

    @staticmethod
    def assign_subject(
        *,
        enrollment,
        class_subject,
    ) -> StudentSubject:
        """
        Assign a class subject to a student enrollment.
        """

        return StudentSubjectService.assign_subject(
            enrollment=enrollment,
            class_subject=class_subject,
        )

    @staticmethod
    def activate(
        student_subject: StudentSubject,
    ) -> StudentSubject:
        """
        Activate an existing StudentSubject assignment.
        """

        return StudentSubjectService.activate(
            student_subject
        )

    @staticmethod
    def deactivate(
        student_subject: StudentSubject,
    ) -> StudentSubject:
        """
        Deactivate an existing StudentSubject assignment.
        """

        return StudentSubjectService.deactivate(
            student_subject
        )
