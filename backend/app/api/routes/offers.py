import hashlib
import hmac
import json
from datetime import UTC, datetime, timedelta
from secrets import choice
from string import ascii_uppercase, digits
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.routes.intake import IdempotencyKey, _purge_expired_records
from app.api.routes.public import public_request_exists
from app.core.config import settings
from app.core.crypto import decrypt_pii, encrypt_pii
from app.core.notifications import deliver_email_notification
from app.core.rate_limit import enforce_submission_rate
from app.db.models import (
    EmailNotification,
    PrivateHelpOffer,
    PrivateIntake,
    PublishedRequest,
)
from app.db.session import get_db
from app.schemas.offer import HelpOfferReceipt, HelpOfferSubmission

router = APIRouter()

DatabaseSession = Annotated[Session, Depends(get_db)]


def _offer_reference() -> str:
    suffix = "".join(choice(ascii_uppercase + digits) for _ in range(16))
    return f"CJP-OFFER-{suffix}"


def _request_fingerprint(submission: HelpOfferSubmission) -> str:
    serialized = json.dumps(
        submission.model_dump(),
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    fingerprint_key = hashlib.sha256(
        b"cjp-offer-idempotency-v1:" + settings.encryption_key
    ).digest()
    return hmac.new(fingerprint_key, serialized, hashlib.sha256).hexdigest()


def _notification_status(db: Session, offer_id: str) -> str:
    status_value = db.scalar(
        select(EmailNotification.status).where(EmailNotification.offer_id == offer_id)
    )
    if status_value == "pending":
        return "queued"
    return status_value or "not-available"


def _receipt(db: Session, offer: PrivateHelpOffer) -> HelpOfferReceipt:
    return HelpOfferReceipt(
        reference_code=offer.reference_code,
        status="received",
        notification_status=_notification_status(db, offer.id),
    )


def _replay_or_conflict(
    db: Session,
    offer: PrivateHelpOffer,
    request_fingerprint: str,
) -> HelpOfferReceipt:
    if not hmac.compare_digest(offer.request_fingerprint, request_fingerprint):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This submission key was already used for different offer details",
        )
    return _receipt(db, offer)


def _queue_requester_notification(
    db: Session,
    offer: PrivateHelpOffer,
    submission: HelpOfferSubmission,
    now: datetime,
) -> EmailNotification | None:
    published_request = db.scalar(
        select(PublishedRequest).where(
            PublishedRequest.public_code == submission.public_code,
            PublishedRequest.status == "published",
        )
    )
    if published_request is None:
        return None

    requester = db.scalar(
        select(PrivateIntake).where(PrivateIntake.id == published_request.intake_id)
    )
    if requester is None:
        return None

    support_label = {
        "fund": "funding this need",
        "supplies": "providing supplies",
        "delivery": "helping with delivery",
        "volunteer": "volunteering time",
    }[submission.support_type]
    helper_message = submission.message or "No additional message was provided."
    requester_instagram = (
        decrypt_pii(
            requester.instagram_ciphertext,
            field="intake.instagram",
        )
        if requester.instagram_ciphertext
        else None
    )
    requester_instagram_label = (
        f"@{requester_instagram}" if requester_instagram else "Not provided"
    )
    helper_instagram_label = (
        f"@{submission.instagram_id}" if submission.instagram_id else "Not provided"
    )
    payload = json.dumps(
        {
            "subject": f"A helper responded to {submission.public_code}",
            "text_body": (
                "Hello,\n\n"
                "A helper has responded to your request on CJP Mutual-Aid.\n\n"
                f"Request: {published_request.public_summary}\n"
                f"Offer: {support_label}\n"
                f"Helper name: {submission.name}\n"
                f"Helper email: {submission.email}\n"
                f"Requester Instagram: {requester_instagram_label}\n"
                f"Helper Instagram: {helper_instagram_label}\n"
                f"Message: {helper_message}\n"
                f"Offer reference: {offer.reference_code}\n\n"
                "For safety, confirm the details before arranging a handoff. "
                "CJP Mutual-Aid connects requesters and helpers but does not "
                "collect money or goods.\n"
            ),
        },
        ensure_ascii=True,
        separators=(",", ":"),
    )
    notification = EmailNotification(
        offer_id=offer.id,
        recipient_ciphertext=encrypt_pii(
            decrypt_pii(requester.email_ciphertext, field="intake.email"),
            field="notification.recipient",
        ),
        payload_ciphertext=encrypt_pii(
            payload,
            field="notification.payload",
        ),
        status="pending",
        attempts=0,
        created_at=now,
        updated_at=now,
    )
    db.add(notification)
    return notification


@router.post(
    "/offers",
    response_model=HelpOfferReceipt,
    status_code=status.HTTP_201_CREATED,
)
def submit_help_offer(
    submission: HelpOfferSubmission,
    request: Request,
    background_tasks: BackgroundTasks,
    db: DatabaseSession,
    idempotency_key: IdempotencyKey,
) -> HelpOfferReceipt:
    enforce_submission_rate(request)
    if not public_request_exists(submission.public_code, db):
        raise HTTPException(status_code=404, detail="Public request not found")

    request_fingerprint = _request_fingerprint(submission)
    existing = db.scalar(
        select(PrivateHelpOffer).where(
            PrivateHelpOffer.idempotency_key == idempotency_key
        )
    )
    if existing:
        return _replay_or_conflict(db, existing, request_fingerprint)

    now = datetime.now(UTC)
    _purge_expired_records(db, now)

    for _ in range(5):
        offer = PrivateHelpOffer(
            reference_code=_offer_reference(),
            idempotency_key=idempotency_key,
            request_fingerprint=request_fingerprint,
            public_code=submission.public_code,
            support_type=submission.support_type,
            name_ciphertext=encrypt_pii(submission.name, field="offer.name"),
            email_ciphertext=encrypt_pii(submission.email, field="offer.email"),
            instagram_ciphertext=(
                encrypt_pii(submission.instagram_id, field="offer.instagram")
                if submission.instagram_id
                else None
            ),
            message_ciphertext=encrypt_pii(submission.message, field="offer.message"),
            status="received",
            created_at=now,
            retention_expires_at=now + timedelta(days=settings.pii_retention_days),
        )
        db.add(offer)
        try:
            db.flush()
            notification = _queue_requester_notification(
                db,
                offer,
                submission,
                now,
            )
            db.commit()
            if notification is not None:
                background_tasks.add_task(
                    deliver_email_notification,
                    notification.id,
                    db.get_bind(),
                )
            return _receipt(db, offer)
        except IntegrityError:
            db.rollback()
            existing = db.scalar(
                select(PrivateHelpOffer).where(
                    PrivateHelpOffer.idempotency_key == idempotency_key
                )
            )
            if existing:
                return _replay_or_conflict(db, existing, request_fingerprint)

    raise RuntimeError("Could not allocate a unique offer reference code")
