from datetime import date

from django.db import IntegrityError
from django.test import TestCase

from apps.academic_core.models import AcademicSession
from apps.class_core.models import SchoolClass
from apps.class_subject_core.models import ClassSubject
from apps.enrollment_core.models import Enrollment
from apps.platform_core.models import Tenant
from apps.student_core.models import Student
from apps.student_subject_core.application.student_subject_application import (
    StudentSubjectApplication,
)
from apps.student_subject_core.models import StudentSubject
from apps.student_subject_core.repositories import (
    StudentSubjectRepository,
)
from apps.subject_core.models import Subject
from apps.tenant_core.models import (
    AcademicYear,
    Campus,
    Organization,
    School,
)


class StudentSubjectCoreTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        # ---------------------------------------------------------
        # TENANT
        # ---------------------------------------------------------
        cls.tenant = Tenant.objects.create(
            name="Student Subject Test Tenant",
            slug="student-subject-test-tenant",
        )

        # ---------------------------------------------------------
        # ORGANIZATION
        # ---------------------------------------------------------
        cls.organization = Organization.objects.create(
            tenant=cls.tenant,
            code="SST-ORG",
            name="Student Subject Test Organization",
        )

        # ---------------------------------------------------------
        # SCHOOL
        # ---------------------------------------------------------
        cls.school = School.objects.create(
            organization=cls.organization,
            code="SST-SCH",
            name="Student Subject Test School",
        )

        # ---------------------------------------------------------
        # CAMPUS
        # ---------------------------------------------------------
        cls.campus = Campus.objects.create(
            school=cls.school,
            code="MAIN",
            name="Main Campus",
        )

        # ---------------------------------------------------------
        # ACADEMIC YEAR
        # ---------------------------------------------------------
        cls.academic_year = AcademicYear.objects.create(
            organization=cls.organization,
            name="2026/2027",
            start_date=date(2026, 9, 1),
            end_date=date(2027, 7, 31),
            status=AcademicYear.Status.ACTIVE,
        )

        # ---------------------------------------------------------
        # ACADEMIC SESSION
        # ---------------------------------------------------------
        cls.academic_session = AcademicSession.objects.create(
            tenant=cls.tenant,
            organization=cls.organization,
            school=cls.school,
            campus=cls.campus,
            academic_year=cls.academic_year,
            name="2026/2027 Academic Session",
            code="2026-27",
            start_date=date(2026, 9, 1),
            end_date=date(2027, 7, 31),
            status=AcademicSession.Status.ACTIVE,
        )

        # ---------------------------------------------------------
        # SCHOOL CLASS
        # ---------------------------------------------------------
        cls.school_class = SchoolClass.objects.create(
            tenant=cls.tenant,
            organization=cls.organization,
            school=cls.school,
            campus=cls.campus,
            academic_session=cls.academic_session,
            name="JSS 1",
            code="JSS1",
            level="JSS 1",
            section="A",
            capacity=40,
            status=SchoolClass.Status.ACTIVE,
        )

        # ---------------------------------------------------------
        # SUBJECT
        # ---------------------------------------------------------
        cls.subject = Subject.objects.create(
            tenant=cls.tenant,
            organization=cls.organization,
            school=cls.school,
            name="Mathematics",
            code="MATH",
            description="Mathematics",
            status=Subject.Status.ACTIVE,
        )

        # ---------------------------------------------------------
        # CLASS SUBJECT
        # ---------------------------------------------------------
        cls.class_subject = ClassSubject.objects.create(
            tenant=cls.tenant,
            organization=cls.organization,
            school=cls.school,
            campus=cls.campus,
            academic_session=cls.academic_session,
            school_class=cls.school_class,
            subject=cls.subject,
            status=ClassSubject.Status.ACTIVE,
        )

        # ---------------------------------------------------------
        # STUDENT
        # ---------------------------------------------------------
        cls.student = Student.objects.create(
            school=cls.school,
            campus=cls.campus,
            admission_number="SST-001",
            student_number="STU-001",
            first_name="John",
            last_name="Doe",
            gender=Student.Gender.MALE,
            status=Student.Status.ACTIVE,
            admission_date=date(2026, 9, 1),
        )

        # ---------------------------------------------------------
        # ENROLLMENT
        # ---------------------------------------------------------
        cls.enrollment = Enrollment.objects.create(
            tenant=cls.tenant,
            organization=cls.organization,
            school=cls.school,
            campus=cls.campus,
            student=cls.student,
            academic_session=cls.academic_session,
            school_class=cls.school_class,
            enrollment_date=date(2026, 9, 1),
            status=Enrollment.Status.ACTIVE,
        )

    # =============================================================
    # ASSIGNMENT
    # =============================================================

    def test_assign_subject_creates_student_subject(self):
        student_subject = StudentSubjectApplication.assign_subject(
            enrollment=self.enrollment,
            class_subject=self.class_subject,
        )

        self.assertIsInstance(
            student_subject,
            StudentSubject,
        )

        self.assertEqual(
            student_subject.enrollment,
            self.enrollment,
        )

        self.assertEqual(
            student_subject.class_subject,
            self.class_subject,
        )

        self.assertEqual(
            student_subject.status,
            StudentSubject.Status.ACTIVE,
        )

        self.assertTrue(
            StudentSubject.objects.filter(
                enrollment=self.enrollment,
                class_subject=self.class_subject,
            ).exists()
        )

    def test_assign_subject_prevents_duplicate_assignment(self):
        StudentSubjectApplication.assign_subject(
            enrollment=self.enrollment,
            class_subject=self.class_subject,
        )

        with self.assertRaises(ValueError):
            StudentSubjectApplication.assign_subject(
                enrollment=self.enrollment,
                class_subject=self.class_subject,
            )

        self.assertEqual(
            StudentSubject.objects.filter(
                enrollment=self.enrollment,
                class_subject=self.class_subject,
            ).count(),
            1,
        )

    # =============================================================
    # REPOSITORY
    # =============================================================

    def test_repository_exists_returns_true_for_assignment(self):
        StudentSubject.objects.create(
            enrollment=self.enrollment,
            class_subject=self.class_subject,
        )

        self.assertTrue(
            StudentSubjectRepository.exists(
                self.enrollment,
                self.class_subject,
            )
        )

    def test_repository_exists_returns_false_when_not_assigned(self):
        self.assertFalse(
            StudentSubjectRepository.exists(
                self.enrollment,
                self.class_subject,
            )
        )

    def test_repository_get_by_enrollment_and_class_subject(self):
        student_subject = StudentSubject.objects.create(
            enrollment=self.enrollment,
            class_subject=self.class_subject,
        )

        result = (
            StudentSubjectRepository
            .get_by_enrollment_and_class_subject(
                self.enrollment,
                self.class_subject,
            )
        )

        self.assertEqual(result, student_subject)

    def test_repository_list_by_enrollment(self):
        student_subject = StudentSubject.objects.create(
            enrollment=self.enrollment,
            class_subject=self.class_subject,
        )

        result = list(
            StudentSubjectRepository.list_by_enrollment(
                self.enrollment,
            )
        )

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0], student_subject)

    def test_repository_list_active_by_enrollment(self):
        active_assignment = StudentSubject.objects.create(
            enrollment=self.enrollment,
            class_subject=self.class_subject,
            status=StudentSubject.Status.ACTIVE,
        )

        result = list(
            StudentSubjectRepository.list_active_by_enrollment(
                self.enrollment,
            )
        )

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0], active_assignment)

    def test_repository_list_active_excludes_inactive_assignment(self):
        StudentSubject.objects.create(
            enrollment=self.enrollment,
            class_subject=self.class_subject,
            status=StudentSubject.Status.INACTIVE,
        )

        result = list(
            StudentSubjectRepository.list_active_by_enrollment(
                self.enrollment,
            )
        )

        self.assertEqual(result, [])

    def test_repository_list_by_class_subject(self):
        student_subject = StudentSubject.objects.create(
            enrollment=self.enrollment,
            class_subject=self.class_subject,
        )

        result = list(
            StudentSubjectRepository.list_by_class_subject(
                self.class_subject,
            )
        )

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0], student_subject)

    def test_repository_list_active_by_class_subject(self):
        student_subject = StudentSubject.objects.create(
            enrollment=self.enrollment,
            class_subject=self.class_subject,
            status=StudentSubject.Status.ACTIVE,
        )

        result = list(
            StudentSubjectRepository.list_active_by_class_subject(
                self.class_subject,
            )
        )

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0], student_subject)

    # =============================================================
    # ACTIVATE / DEACTIVATE
    # =============================================================

    def test_deactivate_active_assignment(self):
        student_subject = StudentSubject.objects.create(
            enrollment=self.enrollment,
            class_subject=self.class_subject,
            status=StudentSubject.Status.ACTIVE,
        )

        result = StudentSubjectApplication.deactivate(
            student_subject,
        )

        self.assertEqual(
            result.status,
            StudentSubject.Status.INACTIVE,
        )

        student_subject.refresh_from_db()

        self.assertEqual(
            student_subject.status,
            StudentSubject.Status.INACTIVE,
        )

    def test_deactivate_inactive_assignment_is_idempotent(self):
        student_subject = StudentSubject.objects.create(
            enrollment=self.enrollment,
            class_subject=self.class_subject,
            status=StudentSubject.Status.INACTIVE,
        )

        result = StudentSubjectApplication.deactivate(
            student_subject,
        )

        self.assertEqual(
            result.status,
            StudentSubject.Status.INACTIVE,
        )

    def test_activate_inactive_assignment(self):
        student_subject = StudentSubject.objects.create(
            enrollment=self.enrollment,
            class_subject=self.class_subject,
            status=StudentSubject.Status.INACTIVE,
        )

        result = StudentSubjectApplication.activate(
            student_subject,
        )

        self.assertEqual(
            result.status,
            StudentSubject.Status.ACTIVE,
        )

        student_subject.refresh_from_db()

        self.assertEqual(
            student_subject.status,
            StudentSubject.Status.ACTIVE,
        )

    def test_activate_active_assignment_is_idempotent(self):
        student_subject = StudentSubject.objects.create(
            enrollment=self.enrollment,
            class_subject=self.class_subject,
            status=StudentSubject.Status.ACTIVE,
        )

        result = StudentSubjectApplication.activate(
            student_subject,
        )

        self.assertEqual(
            result.status,
            StudentSubject.Status.ACTIVE,
        )

    # =============================================================
    # DATABASE CONSTRAINT
    # =============================================================

    def test_database_prevents_duplicate_assignment(self):
        StudentSubject.objects.create(
            enrollment=self.enrollment,
            class_subject=self.class_subject,
        )

        with self.assertRaises(IntegrityError):
            StudentSubject.objects.create(
                enrollment=self.enrollment,
                class_subject=self.class_subject,
            )
