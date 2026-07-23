import smtplib
import ssl
from email.message import EmailMessage

from app.core.config import settings


class EmailDeliveryError(RuntimeError):
    pass


def _safe_header(value: str, *, name: str) -> str:
    if "\r" in value or "\n" in value:
        raise EmailDeliveryError(f"Invalid {name} header")
    return value


def send_email(*, recipient: str, subject: str, text_body: str) -> None:
    if not settings.smtp_host or not settings.smtp_from_email:
        raise EmailDeliveryError("SMTP is not configured")

    message = EmailMessage()
    message["From"] = _safe_header(settings.smtp_from_email, name="From")
    message["To"] = _safe_header(recipient, name="To")
    message["Subject"] = _safe_header(subject, name="Subject")
    message.set_content(text_body)

    context = ssl.create_default_context()
    try:
        if settings.smtp_use_ssl:
            smtp_connection = smtplib.SMTP_SSL(
                settings.smtp_host,
                settings.smtp_port,
                timeout=settings.smtp_timeout_seconds,
                context=context,
            )
        else:
            smtp_connection = smtplib.SMTP(
                settings.smtp_host,
                settings.smtp_port,
                timeout=settings.smtp_timeout_seconds,
            )
        with smtp_connection as smtp:
            if settings.smtp_starttls:
                smtp.starttls(context=context)
            if settings.smtp_username:
                smtp.login(settings.smtp_username, settings.smtp_password)
            smtp.send_message(message)
    except (OSError, smtplib.SMTPException) as exc:
        raise EmailDeliveryError("SMTP delivery failed") from exc
