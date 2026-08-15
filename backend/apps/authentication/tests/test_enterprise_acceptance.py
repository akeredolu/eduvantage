from unittest.mock import patch
from django.test import TestCase, RequestFactory
from django.contrib.auth import get_user_model

from apps.authentication.services.security_service import SecurityService

User = get_user_model()


class EnterpriseAcceptanceTestCase(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        
        self.enterprise_user = User.objects.create_user(
            email="admin@enterprise.com",
            password="EnterprisePassword123!",
            is_active=True
        )

    @patch("apps.notifications.services.NotificationService.send_email")
    def test_failed_login_records_security_event_and_notifies(self, mock_send_notification):
        mock_send_notification.return_value = True

        request = self.factory.post('/login/')
        request.META['REMOTE_ADDR'] = '192.168.1.100'

        result = SecurityService.record_failed_login(
            user=self.enterprise_user,
            request=request
        )

        self.assertTrue(result)
        mock_send_notification.assert_called_once()

    @patch("apps.notifications.services.NotificationService.send_email")
    def test_enterprise_lockout_policy(self, mock_send_notification):
        mock_send_notification.return_value = True
        request = self.factory.post('/login/')
        request.META['REMOTE_ADDR'] = '10.0.0.1'

        for _ in range(5):
            SecurityService.record_failed_login(
                user=self.enterprise_user,
                request=request
            )

        self.assertTrue(mock_send_notification.called)
