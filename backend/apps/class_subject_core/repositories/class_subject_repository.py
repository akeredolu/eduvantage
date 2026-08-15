from apps.class_subject_core.models import ClassSubject


class ClassSubjectRepository:
    """Repository for ClassSubject persistence operations."""

    @staticmethod
    def create(**kwargs) -> ClassSubject:
        return ClassSubject.objects.create(**kwargs)

    @staticmethod
    def get_by_id(class_subject_id):
        return ClassSubject.objects.filter(
            id=class_subject_id
        ).first()

    @staticmethod
    def get_by_class_and_subject(
        school,
        academic_session,
        school_class,
        subject,
    ):
        return ClassSubject.objects.filter(
            school=school,
            academic_session=academic_session,
            school_class=school_class,
            subject=subject,
        ).first()

    @staticmethod
    def exists(
        school,
        academic_session,
        school_class,
        subject,
    ) -> bool:
        return ClassSubject.objects.filter(
            school=school,
            academic_session=academic_session,
            school_class=school_class,
            subject=subject,
        ).exists()

    @staticmethod
    def list_by_school(
        school,
        academic_session=None,
    ):
        queryset = ClassSubject.objects.filter(
            school=school
        )

        if academic_session is not None:
            queryset = queryset.filter(
                academic_session=academic_session
            )

        return queryset.select_related(
            "school_class",
            "subject",
        ).order_by(
            "school_class__name",
            "subject__name",
        )

    @staticmethod
    def list_by_class(
        school_class,
        academic_session=None,
    ):
        queryset = ClassSubject.objects.filter(
            school_class=school_class
        )

        if academic_session is not None:
            queryset = queryset.filter(
                academic_session=academic_session
            )

        return queryset.select_related(
            "school_class",
            "subject",
        ).order_by(
            "subject__name"
        )

    @staticmethod
    def list_by_subject(
        subject,
        academic_session=None,
    ):
        queryset = ClassSubject.objects.filter(
            subject=subject
        )

        if academic_session is not None:
            queryset = queryset.filter(
                academic_session=academic_session
            )

        return queryset.select_related(
            "school_class",
            "subject",
        ).order_by(
            "school_class__name"
        )

    @staticmethod
    def list_active_by_class(
        school_class,
        academic_session=None,
    ):
        queryset = ClassSubject.objects.filter(
            school_class=school_class,
            status=ClassSubject.Status.ACTIVE,
        )

        if academic_session is not None:
            queryset = queryset.filter(
                academic_session=academic_session
            )

        return queryset.select_related(
            "school_class",
            "subject",
        ).order_by(
            "subject__name"
        )

    @staticmethod
    def save(class_subject: ClassSubject) -> ClassSubject:
        class_subject.save()
        return class_subject
