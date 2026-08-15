from django.db import transaction
from django.utils import timezone

from apps.admission_core.models import AdmissionApplication


class AdmissionService:
    """
    Business logic for admission applications.
    """

    @staticmethod
    @transaction.atomic
    def create_application(
        *,
        tenant,
        organization,
        school,
        campus=None,
        application_number,
        first_name,
        middle_name="",
        last_name,
        date_of_birth=None,
        gender="",
        email="",
        phone="",
        address="",
        status=AdmissionApplication.Status.DRAFT,
    ):
        """
        Create a new admission application.
        """

        return AdmissionApplication.objects.create(
            tenant=tenant,
            organization=organization,
            school=school,
            campus=campus,
            application_number=application_number,
            first_name=first_name,
            middle_name=middle_name,
            last_name=last_name,
            date_of_birth=date_of_birth,
            gender=gender,
            email=email,
            phone=phone,
            address=address,
            status=status,
        )

    @staticmethod
    @transaction.atomic
    def submit(application):
        """
        Submit a draft admission application.
        """

        application.status = AdmissionApplication.Status.SUBMITTED

        application.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )

        return application

    @staticmethod
    @transaction.atomic
    def start_review(application):
        """
        Move a submitted application into review.
        """

        application.status = AdmissionApplication.Status.UNDER_REVIEW

        application.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )

        return application

    @staticmethod
    @transaction.atomic
    def accept(
        application,
        *,
        reviewed_by=None,
        decision_notes="",
    ):
        """
        Accept an admission application.
        """

        application.status = AdmissionApplication.Status.ACCEPTED
        application.reviewed_at = timezone.now()
        application.reviewed_by = reviewed_by
        application.decision_notes = decision_notes

        application.save(
            update_fields=[
                "status",
                "reviewed_at",
                "reviewed_by",
                "decision_notes",
                "updated_at",
            ]
        )

        return application

    @staticmethod
    @transaction.atomic
    def reject(
        application,
        *,
        reviewed_by=None,
        decision_notes="",
    ):
        """
        Reject an admission application.
        """

        application.status = AdmissionApplication.Status.REJECTED
        application.reviewed_at = timezone.now()
        application.reviewed_by = reviewed_by
        application.decision_notes = decision_notes

        application.save(
            update_fields=[
                "status",
                "reviewed_at",
                "reviewed_by",
                "decision_notes",
                "updated_at",
            ]
        )

        return application

    @staticmethod
    @transaction.atomic
    def withdraw(application):
        """
        Withdraw an admission application.
        """

        application.status = AdmissionApplication.Status.WITHDRAWN

        application.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )

        return application
