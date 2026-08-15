from django.db import transaction
from django.db.utils import IntegrityError
from django.test import TestCase

from apps.tenant_core.models import Campus, Organization


class CampusModelTestCase(TestCase):
    def setUp(self):
        self.org_a = Organization.objects.create(
            name="Alpha Education Trust",
            code="ALPHA",
        )
        self.org_b = Organization.objects.create(
            name="Beta Academy Group",
            code="BETA",
        )

    def test_campus_creation_and_defaults(self):
        campus = Campus.objects.create(
            organization=self.org_a,
            code="MAIN",
            name="Main Campus",
        )

        self.assertEqual(campus.organization, self.org_a)
        self.assertEqual(campus.code, "MAIN")
        self.assertEqual(campus.country, "Nigeria")
        self.assertFalse(campus.is_main)
        self.assertEqual(campus.status, Campus.Status.ACTIVE)
        self.assertEqual(str(campus), "Alpha Education Trust - Main Campus")

    def test_unique_campus_code_per_organization_enforced(self):
        Campus.objects.create(
            organization=self.org_a,
            code="MAIN",
            name="Alpha Main",
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Campus.objects.create(
                    organization=self.org_a,
                    code="MAIN",
                    name="Alpha Duplicate Code",
                )

    def test_same_campus_code_allowed_across_different_organizations(self):
        campus_a = Campus.objects.create(
            organization=self.org_a,
            code="MAIN",
            name="Alpha Main",
        )
        campus_b = Campus.objects.create(
            organization=self.org_b,
            code="MAIN",
            name="Beta Main",
        )

        self.assertNotEqual(campus_a.organization, campus_b.organization)
        self.assertEqual(campus_a.code, campus_b.code)
        self.assertEqual(Campus.objects.count(), 2)
