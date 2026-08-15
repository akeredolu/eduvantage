from datetime import timedelta
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from apps.authentication.models import UserSession
from apps.authentication.selectors.session_metrics_selectors import SessionMetricsSelector
from apps.platform_core.models import Tenant

User = get_user_model()


class SessionMetricsTestCase(TestCase):
    def setUp(self):
        self.tenant = Tenant.objects.create(
            name="School Alpha", 
            slug="school-alpha", 
            schema_name="tenant_alpha"
        )
        
        # Create Users
        self.teacher = User.objects.create_user(email="teacher@school.com", password="Pass123!")
        self.student = User.objects.create_user(email="student@school.com", password="Pass123!")
        self.offline_user = User.objects.create_user(
            email="offline@school.com", password="Pass123!"
        )

        now = timezone.now()

        # Teacher active 2 mins ago (Online)
        UserSession.objects.create(
            user=self.teacher,
            tenant=self.tenant,
            session_key="sess_teacher",
            is_active=True,
            last_activity=now - timedelta(minutes=2),
        )

        # Student active 1 min ago (Online)
        UserSession.objects.create(
            user=self.student,
            tenant=self.tenant,
            session_key="sess_student",
            is_active=True,
            last_activity=now - timedelta(minutes=1),
        )

        # Offline user active 15 mins ago (Outside default 5-min threshold)
        UserSession.objects.create(
            user=self.offline_user,
            tenant=self.tenant,
            session_key="sess_offline",
            is_active=True,
            last_activity=now - timedelta(minutes=15),
        )

    def test_metrics_selector_counts(self):
        metrics = SessionMetricsSelector.get_realtime_presence_metrics(tenant=self.tenant, minutes=5)

        self.assertEqual(metrics["active_sessions"], 2)
        self.assertEqual(metrics["total_online_users"], 2)

    def test_metrics_selector_window_extension(self):
        # Extending window to 20 minutes should capture the offline user as well
        metrics = SessionMetricsSelector.get_realtime_presence_metrics(tenant=self.tenant, minutes=20)

        self.assertEqual(metrics["active_sessions"], 3)
        self.assertEqual(metrics["total_online_users"], 3)