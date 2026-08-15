from datetime import date

from apps.academic_core.models import AcademicSession
from apps.academic_core.repositories import AcademicSessionRepository


class AcademicSessionService:
    """
    Business service responsible for AcademicSession lifecycle operations.
    """

    @staticmethod
    def create_session(
        *,
        tenant,
        organization,
        school,
        campus,
        academic_year,
        name: str,
        code: str,
        start_date: date,
        end_date: date,
        status=AcademicSession.Status.UPCOMING,
    ) -> AcademicSession:

        if start_date > end_date:
            raise ValueError(
                "Session start date cannot be after end date."
            )

        if AcademicSessionRepository.exists(school, code):
            raise ValueError(
                f"Academic session code '{code}' already exists "
                f"for this school."
            )

        if AcademicSessionRepository.get_by_name(school, name):
            raise ValueError(
                f"Academic session name '{name}' already exists "
                f"for this school."
            )

        return AcademicSessionRepository.create(
            tenant=tenant,
            organization=organization,
            school=school,
            campus=campus,
            academic_year=academic_year,
            name=name,
            code=code,
            start_date=start_date,
            end_date=end_date,
            status=status,
        )

    @staticmethod
    def activate(session: AcademicSession) -> AcademicSession:
        session.status = AcademicSession.Status.ACTIVE
        return AcademicSessionRepository.save(session)

    @staticmethod
    def close(session: AcademicSession) -> AcademicSession:
        session.status = AcademicSession.Status.CLOSED
        return AcademicSessionRepository.save(session)

    @staticmethod
    def reopen(session: AcademicSession) -> AcademicSession:
        session.status = AcademicSession.Status.ACTIVE
        return AcademicSessionRepository.save(session)

    @staticmethod
    def update_dates(
        session: AcademicSession,
        *,
        start_date: date,
        end_date: date,
    ) -> AcademicSession:

        if start_date > end_date:
            raise ValueError(
                "Session start date cannot be after end date."
            )

        session.start_date = start_date
        session.end_date = end_date

        return AcademicSessionRepository.save(session)
