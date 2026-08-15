from apps.student_subject_core.models import StudentSubject
from apps.student_subject_core.repositories import StudentSubjectRepository


class StudentSubjectService:
    """Service responsible for StudentSubject business operations."""

    @staticmethod
    def assign_subject(
        *,
        enrollment,
        class_subject,
    ) -> StudentSubject:

        if StudentSubjectRepository.exists(
            enrollment,
            class_subject,
        ):
            raise ValueError(
                "Subject is already assigned to this student."
            )

        return StudentSubjectRepository.create(
            enrollment=enrollment,
            class_subject=class_subject,
            status=StudentSubject.Status.ACTIVE,
        )

    @staticmethod
    def activate(
        student_subject: StudentSubject,
    ) -> StudentSubject:

        if student_subject.status == StudentSubject.Status.ACTIVE:
            return student_subject

        if student_subject.status != StudentSubject.Status.INACTIVE:
            raise ValueError(
                f"Cannot activate StudentSubject from status "
                f"{student_subject.status}."
            )

        student_subject.status = StudentSubject.Status.ACTIVE
        student_subject.save(
            update_fields=["status", "updated_at"]
        )

        return student_subject

    @staticmethod
    def deactivate(
        student_subject: StudentSubject,
    ) -> StudentSubject:

        if student_subject.status == StudentSubject.Status.INACTIVE:
            return student_subject

        if student_subject.status != StudentSubject.Status.ACTIVE:
            raise ValueError(
                f"Cannot deactivate StudentSubject from status "
                f"{student_subject.status}."
            )

        student_subject.status = StudentSubject.Status.INACTIVE
        student_subject.save(
            update_fields=["status", "updated_at"]
        )

        return student_subject
