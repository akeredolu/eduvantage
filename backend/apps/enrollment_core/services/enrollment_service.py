from datetime import date

from apps.enrollment_core.models import Enrollment
from apps.enrollment_core.repositories import EnrollmentRepository


class EnrollmentService:
    """
    Service responsible for Enrollment business operations.
    """

    @staticmethod
    def create_enrollment(
        *,
        tenant,
        organization,
        school,
        campus,
        student,
        academic_session,
        school_class,
        enrollment_date=None,
        notes="",
    ) -> Enrollment:

        if enrollment_date is None:
            enrollment_date = date.today()

        if EnrollmentRepository.exists(
            school,
            student,
            academic_session,
        ):
            raise ValueError(
                "Student is already enrolled in this academic session."
            )

        return EnrollmentRepository.create(
            tenant=tenant,
            organization=organization,
            school=school,
            campus=campus,
            student=student,
            academic_session=academic_session,
            school_class=school_class,
            enrollment_date=enrollment_date,
            status=Enrollment.Status.ACTIVE,
            notes=notes,
        )

    @staticmethod
    def activate(enrollment: Enrollment) -> Enrollment:
        if enrollment.status == Enrollment.Status.ACTIVE:
            return enrollment

        if enrollment.status != Enrollment.Status.WITHDRAWN:
            raise ValueError(
                f"Cannot activate enrollment from status "
                f"{enrollment.status}."
            )

        enrollment.status = Enrollment.Status.ACTIVE
        enrollment.save(update_fields=["status", "updated_at"])

        return enrollment

    @staticmethod
    def complete(enrollment: Enrollment) -> Enrollment:
        if enrollment.status != Enrollment.Status.ACTIVE:
            raise ValueError(
                "Only an active enrollment can be completed."
            )

        enrollment.status = Enrollment.Status.COMPLETED
        enrollment.save(update_fields=["status", "updated_at"])

        return enrollment

    @staticmethod
    def withdraw(enrollment: Enrollment) -> Enrollment:
        if enrollment.status != Enrollment.Status.ACTIVE:
            raise ValueError(
                "Only an active enrollment can be withdrawn."
            )

        enrollment.status = Enrollment.Status.WITHDRAWN
        enrollment.save(update_fields=["status", "updated_at"])

        return enrollment

    @staticmethod
    def transfer(enrollment: Enrollment) -> Enrollment:
        if enrollment.status != Enrollment.Status.ACTIVE:
            raise ValueError(
                "Only an active enrollment can be transferred."
            )

        enrollment.status = Enrollment.Status.TRANSFERRED
        enrollment.save(update_fields=["status", "updated_at"])

        return enrollment

    @staticmethod
    def change_class(
        enrollment: Enrollment,
        school_class,
    ) -> Enrollment:

        if enrollment.status != Enrollment.Status.ACTIVE:
            raise ValueError(
                "Only an active enrollment can change class."
            )

        enrollment.school_class = school_class
        enrollment.save(
            update_fields=["school_class", "updated_at"]
        )

        return enrollment

    @staticmethod
    def update_notes(
        enrollment: Enrollment,
        notes: str,
    ) -> Enrollment:

        enrollment.notes = notes
        enrollment.save(update_fields=["notes", "updated_at"])

        return enrollment
