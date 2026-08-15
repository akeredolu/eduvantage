from datetime import date, timedelta
from django.db import transaction
from django.db.utils import IntegrityError
from django.test import TestCase

from apps.tenant_core.models import AcademicTerm, AcademicYear, Organization


class AcademicCalendarTestCase(TestCase):
    def setUp(self):
        self.org = Organization.objects.create(
            name="Global Scholars Academy",
            code="GSA",
        )
        self.academic_year = AcademicYear.objects.create(
            organization=self.org,
            name="2026/2027",
            start_date=date(2026, 9, 1),
            end_date=date(2027, 7, 31),
            status=AcademicYear.Status.ACTIVE,
        )

    def test_academic_year_creation_and_defaults(self):
        self.assertEqual(self.academic_year.organization, self.org)
        self.assertEqual(self.academic_year.name, "2026/2027")
        self.assertEqual(self.academic_year.status, AcademicYear.Status.ACTIVE)
        self.assertEqual(str(self.academic_year), "2026/2027")

    def test_unique_academic_year_name_per_organization(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                AcademicYear.objects.create(
                    organization=self.org,
                    name="2026/2027",  # Duplicate name under same org
                    start_date=date(2026, 9, 1),
                    end_date=date(2027, 7, 31),
                )

    def test_academic_term_creation_and_constraints(self):
        # 1. Create first term with order=1
        term1 = AcademicTerm.objects.create(
            academic_year=self.academic_year,
            name="First Term",
            start_date=self.academic_year.start_date,
            end_date=self.academic_year.start_date + timedelta(days=90),
            order=1,
        )
        self.assertEqual(term1.order, 1)
        self.assertEqual(str(term1), "2026/2027 - First Term")

        # 2. Assert duplicate order raises IntegrityError inside atomic block
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                AcademicTerm.objects.create(
                    academic_year=self.academic_year,
                    name="Duplicate Order Term",
                    start_date=self.academic_year.start_date + timedelta(days=91),
                    end_date=self.academic_year.start_date + timedelta(days=180),
                    order=1,  # Triggers unique_term_order_per_year
                )

        # 3. Assert duplicate name raises IntegrityError inside atomic block
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                AcademicTerm.objects.create(
                    academic_year=self.academic_year,
                    name="First Term",  # Triggers unique_term_name_per_year
                    start_date=self.academic_year.start_date + timedelta(days=91),
                    end_date=self.academic_year.start_date + timedelta(days=180),
                    order=2,
                )

        # 4. Create second term with order=2 successfully
        term2 = AcademicTerm.objects.create(
            academic_year=self.academic_year,
            name="Second Term",
            start_date=self.academic_year.start_date + timedelta(days=91),
            end_date=self.academic_year.start_date + timedelta(days=180),
            order=2,
        )
        self.assertEqual(term2.order, 2)
        self.assertEqual(
            AcademicTerm.objects.filter(academic_year=self.academic_year).count(), 2
        )
