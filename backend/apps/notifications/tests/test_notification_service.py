from django.core import mail
from django.test import TestCase
from apps.notifications.services import NotificationService
from apps.notifications.listeners import AuthenticationNotificationListener


class DummyEvent:
    def __init__(self, email, reset_link=None):
        self.payload = {"email": email, "reset_link": reset_link}
        self.email = email
        self.reset_link = reset_link


class NotificationServiceTestCase(TestCase):

    def test_send_email_renders_template_and_dispatches(self):
        recipient = "user@eduvantage.com"
        subject = "Welcome Test"
        template = "notifications/authentication/welcome.html"
        context = {"email": recipient}

        success = NotificationService.send_email(
            recipient=recipient,
            subject=subject,
            template_name=template,
            context=context,
        )

        self.assertTrue(success)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].subject, subject)
        self.assertIn(recipient, mail.outbox[0].to)

    def test_listener_handles_account_locked_event(self):
        event = DummyEvent(email="locked.user@eduvantage.com")
        AuthenticationNotificationListener.handle_account_locked(event)

        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].subject, "Security Alert: Account Locked")
        self.assertIn("locked.user@eduvantage.com", mail.outbox[0].to)
