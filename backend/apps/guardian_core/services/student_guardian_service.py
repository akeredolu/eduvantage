from django.db import transaction

from apps.guardian_core.models import StudentGuardian
from apps.guardian_core.repositories import (
    StudentGuardianRepository,
)


class StudentGuardianService:
    """
    Business logic for linking guardians to students.
    """

    @staticmethod
    @transaction.atomic
    def link(
        *,
        student,
        guardian,
        relationship_type,
        is_primary=False,
        is_emergency_contact=False,
        authorized_for_pickup=False,
        notes="",
    ):
        """
        Create a student-guardian relationship.

        The database constraint guarantees that the same
        guardian cannot be linked to the same student twice.
        """

        link = StudentGuardianRepository.get_link(
            student=student,
            guardian=guardian,
        )

        if link:
            raise ValueError(
                "Guardian is already linked to this student."
            )

        if is_primary:
            StudentGuardian.objects.filter(
                student=student,
                is_primary=True,
            ).update(
                is_primary=False,
            )

        return StudentGuardianRepository.create(
            student=student,
            guardian=guardian,
            relationship_type=relationship_type,
            is_primary=is_primary,
            is_emergency_contact=is_emergency_contact,
            authorized_for_pickup=authorized_for_pickup,
            notes=notes,
        )

    @staticmethod
    @transaction.atomic
    def set_primary(link):
        """
        Make this guardian the student's primary guardian.
        """

        StudentGuardian.objects.filter(
            student=link.student,
            is_primary=True,
        ).exclude(
            pk=link.pk,
        ).update(
            is_primary=False,
        )

        link.is_primary = True

        link.save(
            update_fields=[
                "is_primary",
                "updated_at",
            ]
        )

        return link

    @staticmethod
    def set_emergency_contact(
        link,
        enabled=True,
    ):
        """
        Set or remove emergency-contact status.
        """

        link.is_emergency_contact = enabled

        link.save(
            update_fields=[
                "is_emergency_contact",
                "updated_at",
            ]
        )

        return link

    @staticmethod
    def authorize_pickup(
        link,
        enabled=True,
    ):
        """
        Set or remove pickup authorization.
        """

        link.authorized_for_pickup = enabled

        link.save(
            update_fields=[
                "authorized_for_pickup",
                "updated_at",
            ]
        )

        return link

    @staticmethod
    @transaction.atomic
    def unlink(link):
        """
        Remove a guardian-student relationship.
        """

        StudentGuardianRepository.delete(link)

    @staticmethod
    def list_by_student(student):
        return StudentGuardianRepository.list_by_student(
            student
        )

    @staticmethod
    def list_by_guardian(guardian):
        return StudentGuardianRepository.list_by_guardian(
            guardian
        )
