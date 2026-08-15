from apps.class_subject_core.models import ClassSubject
from apps.class_subject_core.repositories import ClassSubjectRepository


class ClassSubjectService:
    """Service responsible for ClassSubject business operations."""

    @staticmethod
    def assign_subject(
        *,
        tenant,
        organization,
        school,
        campus,
        academic_session,
        school_class,
        subject,
    ) -> ClassSubject:

        # ---------------------------------------------------------
        # TENANT BOUNDARY
        # ---------------------------------------------------------

        object_tenant_ids = {
            getattr(organization, "tenant_id", None),
            getattr(school, "tenant_id", None),
            getattr(campus, "tenant_id", None),
            getattr(academic_session, "tenant_id", None),
            getattr(school_class, "tenant_id", None),
            getattr(subject, "tenant_id", None),
        }

        object_tenant_ids.discard(None)

        if object_tenant_ids and (
            len(object_tenant_ids) != 1
            or tenant.id not in object_tenant_ids
        ):
            raise ValueError(
                "All ClassSubject objects must belong to the supplied tenant."
            )

        # ---------------------------------------------------------
        # ORGANIZATION / SCHOOL BOUNDARY
        # ---------------------------------------------------------

        if school.organization_id != organization.id:
            raise ValueError(
                "School does not belong to the supplied organization."
            )

        if academic_session.organization_id != organization.id:
            raise ValueError(
                "Academic session does not belong to the supplied organization."
            )

        # ---------------------------------------------------------
        # SCHOOL BOUNDARY
        # ---------------------------------------------------------

        if campus.school_id != school.id:
            raise ValueError(
                "Campus does not belong to the supplied school."
            )

        if school_class.school_id != school.id:
            raise ValueError(
                "Class does not belong to the supplied school."
            )

        if subject.school_id != school.id:
            raise ValueError(
                "Subject does not belong to the supplied school."
            )

        # ---------------------------------------------------------
        # ACADEMIC SESSION / CLASS BOUNDARY
        # ---------------------------------------------------------

        if school_class.academic_session_id != academic_session.id:
            raise ValueError(
                "Class does not belong to the supplied academic session."
            )

        # ---------------------------------------------------------
        # DUPLICATE PROTECTION
        # ---------------------------------------------------------

        if ClassSubjectRepository.exists(
            school,
            academic_session,
            school_class,
            subject,
        ):
            raise ValueError(
                "Subject is already assigned to this class "
                "in this academic session."
            )

        # ---------------------------------------------------------
        # CREATE
        # ---------------------------------------------------------

        return ClassSubjectRepository.create(
            tenant=tenant,
            organization=organization,
            school=school,
            campus=campus,
            academic_session=academic_session,
            school_class=school_class,
            subject=subject,
            status=ClassSubject.Status.ACTIVE,
        )

    @staticmethod
    def activate(
        assignment: ClassSubject,
    ) -> ClassSubject:

        if assignment.status == ClassSubject.Status.ACTIVE:
            return assignment

        if assignment.status != ClassSubject.Status.INACTIVE:
            raise ValueError(
                f"Cannot activate assignment from status "
                f"{assignment.status}."
            )

        assignment.status = ClassSubject.Status.ACTIVE
        assignment.save(
            update_fields=["status", "updated_at"]
        )

        return assignment

    @staticmethod
    def deactivate(
        assignment: ClassSubject,
    ) -> ClassSubject:

        if assignment.status == ClassSubject.Status.INACTIVE:
            return assignment

        if assignment.status != ClassSubject.Status.ACTIVE:
            raise ValueError(
                f"Cannot deactivate assignment from status "
                f"{assignment.status}."
            )

        assignment.status = ClassSubject.Status.INACTIVE
        assignment.save(
            update_fields=["status", "updated_at"]
        )

        return assignment
