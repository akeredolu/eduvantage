from apps.student_subject_core.models import StudentSubject


class StudentSubjectRepository:
    """Data-access operations for StudentSubject."""

    @staticmethod
    def create(
        *,
        enrollment,
        class_subject,
        status=StudentSubject.Status.ACTIVE,
    ) -> StudentSubject:
        return StudentSubject.objects.create(
            enrollment=enrollment,
            class_subject=class_subject,
            status=status,
        )

    @staticmethod
    def get_by_enrollment_and_class_subject(
        enrollment,
        class_subject,
    ):
        return StudentSubject.objects.filter(
            enrollment=enrollment,
            class_subject=class_subject,
        ).first()

    @staticmethod
    def exists(
        enrollment,
        class_subject,
    ) -> bool:
        return StudentSubject.objects.filter(
            enrollment=enrollment,
            class_subject=class_subject,
        ).exists()

    @staticmethod
    def list_by_enrollment(enrollment):
        return StudentSubject.objects.filter(
            enrollment=enrollment,
        ).select_related(
            "class_subject",
            "class_subject__school_class",
            "class_subject__subject",
        )

    @staticmethod
    def list_by_class_subject(class_subject):
        return StudentSubject.objects.filter(
            class_subject=class_subject,
        ).select_related(
            "enrollment",
            "enrollment__student",
        )

    @staticmethod
    def list_active_by_enrollment(enrollment):
        return StudentSubject.objects.filter(
            enrollment=enrollment,
            status=StudentSubject.Status.ACTIVE,
        ).select_related(
            "class_subject",
            "class_subject__subject",
        )

    @staticmethod
    def list_active_by_class_subject(class_subject):
        return StudentSubject.objects.filter(
            class_subject=class_subject,
            status=StudentSubject.Status.ACTIVE,
        ).select_related(
            "enrollment",
            "enrollment__student",
        )

    @staticmethod
    def save(student_subject: StudentSubject) -> StudentSubject:
        student_subject.save()
        return student_subject
