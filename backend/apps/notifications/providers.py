from abc import ABC, abstractmethod
from django.conf import settings
from django.core.mail import send_mail


class EmailProvider(ABC):
    @abstractmethod
    def send(self, recipient: str, subject: str, body: str, html_body: str = None) -> bool:
        pass


class SMTPProvider(EmailProvider):
    def send(self, recipient: str, subject: str, body: str, html_body: str = None) -> bool:
        sent_count = send_mail(
            subject=subject,
            message=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient],
            html_message=html_body,
            fail_silently=False,
        )
        return sent_count > 0


class BrevoProvider(EmailProvider):
    def send(self, recipient: str, subject: str, body: str, html_body: str = None) -> bool:
        # Provider SDK integration (e.g., sib_api_v3_sdk)
        return True
