from django.db import IntegrityError

from apps.class_core.models import SchoolClass
from apps.class_core.repositories import SchoolClassRepository


class SchoolClassService:
    """
    Service layer for SchoolClass business operations.
    """

    @staticmethod
    def create_class(
        *,
        tenant,
        organization,
        school,
        campus,
        academic_session,
        name,
        code,
        level="",
        section="",
        capacity=0,
    ) -> SchoolClass:

        if SchoolClassRepository.exists(
            school,
            academic_session,
            code,
        ):
            raise ValueError(
                f"Class code '{code}' already exists "
                f"for this school and academic session."
            )

        existing = SchoolClassRepository.get_by_name(
            school,
            academic_session,
            name,
            section,
        )

        if existing:
            raise ValueError(
                f"Class '{name}' with section '{section}' "
                f"already exists for this academic session."
            )

        if capacity < 0:
            raise ValueError(
                "Class capacity cannot be negative."
            )

        return SchoolClassRepository.create(
            tenant=tenant,
            organization=organization,
            school=school,
            campus=campus,
            academic_session=academic_session,
            name=name,
            code=code,
            level=level,
            section=section,
            capacity=capacity,
            status=SchoolClass.Status.ACTIVE,
        )

    @staticmethod
    def activate(
        school_class: SchoolClass,
    ) -> SchoolClass:

        school_class.status = SchoolClass.Status.ACTIVE

        return SchoolClassRepository.save(
            school_class
        )

    @staticmethod
    def deactivate(
        school_class: SchoolClass,
    ) -> SchoolClass:

        school_class.status = SchoolClass.Status.INACTIVE

        return SchoolClassRepository.save(
            school_class
        )

    @staticmethod
    def update_capacity(
        school_class: SchoolClass,
        capacity: int,
    ) -> SchoolClass:

        if capacity < 0:
            raise ValueError(
                "Class capacity cannot be negative."
            )

        school_class.capacity = capacity

        return SchoolClassRepository.save(
            school_class
        )

    @staticmethod
    def rename(
        school_class: SchoolClass,
        name: str,
        section: str = "",
    ) -> SchoolClass:

        existing = SchoolClassRepository.get_by_name(
            school_class.school,
            school_class.academic_session,
            name,
            section,
        )

        if existing and existing.id != school_class.id:
            raise ValueError(
                f"Class '{name}' with section '{section}' "
                f"already exists for this academic session."
            )

        school_class.name = name
        school_class.section = section

        return SchoolClassRepository.save(
            school_class
        )

    @staticmethod
    def change_code(
        school_class: SchoolClass,
        code: str,
    ) -> SchoolClass:

        existing = SchoolClassRepository.get_by_code(
            school_class.school,
            school_class.academic_session,
            code,
        )

        if existing and existing.id != school_class.id:
            raise ValueError(
                f"Class code '{code}' already exists "
                f"for this academic session."
            )

        school_class.code = code

        return SchoolClassRepository.save(
            school_class
        )
