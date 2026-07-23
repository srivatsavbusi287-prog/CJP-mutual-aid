import json
import logging
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app.core.crypto import decrypt_pii
from app.core.email import EmailDeliveryError, send_email
from app.db.models import EmailNotification
from app.db.session import engine

logger = logging.getLogger(__name__)


def deliver_email_notification(
    notification_id: str,
    database_engine: Engine | None = None,
) -> None:
    with Session(bind=database_engine or engine) as db:
        notification = db.scalar(
            select(EmailNotification).where(EmailNotification.id == notification_id)
        )
        if notification is None or notification.status == "sent":
            return

        notification.attempts += 1
        notification.updated_at = datetime.now(UTC)
        try:
            recipient = decrypt_pii(
                notification.recipient_ciphertext,
                field="notification.recipient",
            )
            payload = json.loads(
                decrypt_pii(
                    notification.payload_ciphertext,
                    field="notification.payload",
                )
            )
            send_email(
                recipient=recipient,
                subject=payload["subject"],
                text_body=payload["text_body"],
            )
        except (EmailDeliveryError, KeyError, TypeError, ValueError):
            logger.exception("Email notification %s could not be delivered", notification.id)
            notification.status = "failed"
            notification.last_error = "delivery-failed"
        else:
            notification.status = "sent"
            notification.last_error = None
            notification.sent_at = datetime.now(UTC)
        finally:
            notification.updated_at = datetime.now(UTC)
            db.commit()
