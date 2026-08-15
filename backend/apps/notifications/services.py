from typing import Any, Dict
from django.template.loader import render_to_string
from django.template.exceptions import TemplateDoesNotExist
from django.utils.html import strip_tags
from apps.notifications.providers import SMTPProvider, EmailProvider


class NotificationService:
    @staticmethod
    def get_email_provider() -> EmailProvider:
        return SMTPProvider()

    @classmethod
    def send_email(
        cls,
        recipient: str,
        subject: str,
        template_name: str,
        context: Dict[str, Any],
    ) -> bool:
        # Render primary HTML template
        html_body = render_to_string(template_name, context)

        # Attempt to render matching .txt template, fallback to stripping tags from HTML
        plain_body = None
        if template_name.endswith(".html"):
            txt_template_name = template_name.replace(".html", ".txt")
            try:
                plain_body = render_to_string(txt_template_name, context)
            except TemplateDoesNotExist:
                plain_body = strip_tags(html_body)
        else:
            plain_body = html_body

        provider = cls.get_email_provider()
        return provider.send(
            recipient=recipient,
            subject=subject,
            body=plain_body,
            html_body=html_body,
        )
