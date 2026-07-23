from datetime import UTC, datetime
from secrets import choice
from string import ascii_uppercase, digits
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.crypto import decrypt_pii
from app.core.notifications import deliver_email_notification
from app.core.security import require_coordinator
from app.db.models import (
    EmailNotification,
    PrivateHelpOffer,
    PrivateIntake,
    PublishedRequest,
)
from app.db.session import get_db
from app.schemas.intake import CoordinatorIntake
from app.schemas.offer import CoordinatorHelpOffer
from app.schemas.publication import (
    NotificationRetryReceipt,
    PublishedRequestReceipt,
    PublishRequestSubmission,
)

router = APIRouter(
    prefix="/admin",
    dependencies=[Depends(require_coordinator)],
)

DatabaseSession = Annotated[Session, Depends(get_db)]
PageSize = Annotated[int, Query(ge=1, le=100)]


def _public_code(need: str) -> str:
    suffix = "".join(choice(ascii_uppercase + digits) for _ in range(12))
    return f"CJP-{need.upper()}-{suffix}"


def _validate_public_copy(
    intake: PrivateIntake,
    submission: PublishRequestSubmission,
) -> None:
    public_copy = f"{submission.public_summary} {submission.public_description}".casefold()
    private_values = [
        decrypt_pii(intake.name_ciphertext, field="intake.name").casefold(),
        decrypt_pii(intake.email_ciphertext, field="intake.email").casefold(),
    ]
    if intake.instagram_ciphertext:
        private_values.append(
            decrypt_pii(
                intake.instagram_ciphertext,
                field="intake.instagram",
            ).casefold()
        )
    if any(value in public_copy for value in private_values):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Public copy contains private requester information",
        )


@router.get("/intakes", response_model=list[CoordinatorIntake])
def list_intakes(db: DatabaseSession, limit: PageSize = 50) -> list[CoordinatorIntake]:
    records = db.scalars(
        select(PrivateIntake).order_by(PrivateIntake.created_at.desc()).limit(limit)
    )
    return [
        CoordinatorIntake(
            tracking_code=record.tracking_code,
            need=record.need,
            need_detail=record.need_detail,
            name=decrypt_pii(record.name_ciphertext, field="intake.name"),
            email=decrypt_pii(record.email_ciphertext, field="intake.email"),
            instagram_id=(
                decrypt_pii(
                    record.instagram_ciphertext,
                    field="intake.instagram",
                )
                if record.instagram_ciphertext
                else None
            ),
            details=decrypt_pii(record.details_ciphertext, field="intake.details"),
            status=record.status,
            location_decision=record.location_decision,
            location_accuracy_band=record.location_accuracy_band,
            location_reason_code=record.location_reason_code,
            service_area_policy_version=record.service_area_policy_version,
            location_checked_at=record.location_checked_at,
            created_at=record.created_at,
            retention_expires_at=record.retention_expires_at,
        )
        for record in records
    ]


@router.get("/offers", response_model=list[CoordinatorHelpOffer])
def list_offers(db: DatabaseSession, limit: PageSize = 50) -> list[CoordinatorHelpOffer]:
    records = list(
        db.scalars(
            select(PrivateHelpOffer)
            .order_by(PrivateHelpOffer.created_at.desc())
            .limit(limit)
        )
    )
    notification_statuses = dict(
        db.execute(
            select(EmailNotification.offer_id, EmailNotification.status).where(
                EmailNotification.offer_id.in_([record.id for record in records])
            )
        )
    )
    response = []
    for record in records:
        response.append(
            CoordinatorHelpOffer(
                reference_code=record.reference_code,
                public_code=record.public_code,
                support_type=record.support_type,
                name=decrypt_pii(record.name_ciphertext, field="offer.name"),
                email=decrypt_pii(record.email_ciphertext, field="offer.email"),
                instagram_id=(
                    decrypt_pii(
                        record.instagram_ciphertext,
                        field="offer.instagram",
                    )
                    if record.instagram_ciphertext
                    else None
                ),
                message=decrypt_pii(record.message_ciphertext, field="offer.message"),
                status=record.status,
                created_at=record.created_at,
                retention_expires_at=record.retention_expires_at,
                notification_status=notification_statuses.get(
                    record.id,
                    "not-available",
                ),
            )
        )
    return response


@router.post(
    "/intakes/{tracking_code}/publish",
    response_model=PublishedRequestReceipt,
    status_code=status.HTTP_201_CREATED,
)
def publish_intake(
    tracking_code: str,
    submission: PublishRequestSubmission,
    db: DatabaseSession,
) -> PublishedRequestReceipt:
    intake = db.scalar(
        select(PrivateIntake).where(PrivateIntake.tracking_code == tracking_code)
    )
    if intake is None:
        raise HTTPException(status_code=404, detail="Intake not found")

    existing = db.scalar(
        select(PublishedRequest).where(PublishedRequest.intake_id == intake.id)
    )
    if existing:
        return PublishedRequestReceipt(
            public_code=existing.public_code,
            status="published",
            verification_time=existing.verification_time,
        )

    _validate_public_copy(intake, submission)
    now = datetime.now(UTC)
    for _ in range(5):
        published_request = PublishedRequest(
            intake_id=intake.id,
            public_code=_public_code(intake.need),
            category=intake.need.replace("-", " ").title(),
            urgency=submission.urgency,
            public_summary=submission.public_summary,
            public_description=submission.public_description,
            public_location_label=submission.public_location_label,
            estimated_cost_min=submission.estimated_cost_min,
            estimated_cost_max=submission.estimated_cost_max,
            currency=submission.currency,
            verification_time=now,
            verification_attestation=submission.verification_attestation,
            status="published",
            created_at=now,
        )
        intake.status = "published"
        db.add(published_request)
        try:
            db.commit()
            return PublishedRequestReceipt(
                public_code=published_request.public_code,
                status="published",
                verification_time=published_request.verification_time,
            )
        except IntegrityError:
            db.rollback()

    raise RuntimeError("Could not allocate a unique public request code")


@router.post("/notifications/retry", response_model=NotificationRetryReceipt)
def retry_email_notifications(
    background_tasks: BackgroundTasks,
    db: DatabaseSession,
    limit: PageSize = 50,
) -> NotificationRetryReceipt:
    if not settings.smtp_configured:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="SMTP delivery is not configured",
        )
    notification_ids = list(
        db.scalars(
            select(EmailNotification.id)
            .where(
                or_(
                    EmailNotification.status == "pending",
                    EmailNotification.status == "failed",
                )
            )
            .order_by(EmailNotification.created_at)
            .limit(limit)
        )
    )
    for notification_id in notification_ids:
        background_tasks.add_task(
            deliver_email_notification,
            notification_id,
            db.get_bind(),
        )
    return NotificationRetryReceipt(queued=len(notification_ids))
