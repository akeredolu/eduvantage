from apps.subject_core.models import Subject
from apps.subject_core.repositories import SubjectRepository


class SubjectService:
    """
    Service layer responsible for Subject business operations.
    """

    @staticmethod
    def create_subject(
        *,
        tenant,
        organization,
        school,
        name: str,
        code: str,
        description: str = "",
    ) -> Subject:

        name = name.strip()
        code = code.strip().upper()

        if not name:
            raise ValueError("Subject name is required.")

        if not code:
            raise ValueError("Subject code is required.")

        if SubjectRepository.get_by_name(
            school=school,
            name=name,
        ):
            raise ValueError(
                f"Subject '{name}' already exists for this school."
            )

        if SubjectRepository.get_by_code(
            school=school,
            code=code,
        ):
            raise ValueError(
                f"Subject code '{code}' already exists for this school."
            )

        return SubjectRepository.create(
            tenant=tenant,
            organization=organization,
            school=school,
            name=name,
            code=code,
            description=description.strip(),
            status=Subject.Status.ACTIVE,
        )

    @staticmethod
    def activate_subject(subject: Subject) -> Subject:
        subject.status = Subject.Status.ACTIVE
        return SubjectRepository.save(subject)

    @staticmethod
    def deactivate_subject(subject: Subject) -> Subject:
        subject.status = Subject.Status.INACTIVE
        return SubjectRepository.save(subject)

    @staticmethod
    def rename_subject(
        subject: Subject,
        name: str,
    ) -> Subject:

        name = name.strip()

        if not name:
            raise ValueError("Subject name is required.")

        existing = SubjectRepository.get_by_name(
            school=subject.school,
            name=name,
        )

        if existing and existing.pk != subject.pk:
            raise ValueError(
                f"Subject '{name}' already exists for this school."
            )

        subject.name = name
        return SubjectRepository.save(subject)

    @staticmethod
    def change_code(
        subject: Subject,
        code: str,
    ) -> Subject:

        code = code.strip().upper()

        if not code:
            raise ValueError("Subject code is required.")

        existing = SubjectRepository.get_by_code(
            school=subject.school,
            code=code,
        )

        if existing and existing.pk != subject.pk:
            raise ValueError(
                f"Subject code '{code}' already exists for this school."
            )

        subject.code = code
        return SubjectRepository.save(subject)

    @staticmethod
    def update_description(
        subject: Subject,
        description: str,
    ) -> Subject:

        subject.description = description.strip()
        return SubjectRepository.save(subject)
