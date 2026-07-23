import hashlib
import hmac
import json
from datetime import UTC, datetime, timedelta
from secrets import choice
from string import ascii_uppercase, digits
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.crypto import encrypt_pii
from app.core.rate_limit import enforce_submission_rate
from app.core.service_area import LocationAssessment, assess_location
from app.db.models import PrivateHelpOffer, PrivateIntake
from app.db.session import get_db
from app.schemas.intake import IntakeReceipt, IntakeSubmission

router = APIRouter()

DatabaseSession = Annotated[Session, Depends(get_db)]
IdempotencyKey = Annotated[
    str,
    Header(
        min_length=8,
        max_length=128,
        pattern=r"^[A-Za-z0-9._:-]+$",
        alias="Idempotency-Key",
    ),
]


def _tracking_code(need: str) -> str:
    suffix = "".join(choice(ascii_uppercase + digits) for _ in range(16))
    return f"CJP-{need[:4].upper()}-{suffix}"


def _purge_expired_records(db: Session, now: datetime) -> None:
    db.execute(delete(PrivateIntake).where(PrivateIntake.retention_expires_at <= now))
    db.execute(delete(PrivateHelpOffer).where(PrivateHelpOffer.retention_expires_at <= now))


def _assess_submission_location(submission: IntakeSubmission) -> LocationAssessment:
    if submission.location is None:
        return assess_location(fallback_reason=submission.location_fallback_reason)
    return assess_location(
        latitude=submission.location.latitude,
        longitude=submission.location.longitude,
        accuracy_meters=submission.location.accuracy_meters,
    )


def _request_fingerprint(
    submission: IntakeSubmission,
    assessment: LocationAssessment,
) -> str:
    semantic_payload = {
        "need": submission.need,
        "need_detail": submission.need_detail,
        "name": submission.name,
        "email": submission.email,
        "instagram_id": submission.instagram_id,
        "details": submission.details,
        "consent": submission.consent,
        "location_decision": assessment.decision,
        "location_accuracy_band": assessment.accuracy_band,
        "location_reason_code": assessment.reason_code,
        "service_area_policy_version": assessment.policy_version,
    }
    serialized = json.dumps(
        semantic_payload,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    fingerprint_key = hashlib.sha256(
        b"cjp-intake-idempotency-v1:" + settings.encryption_key
    ).digest()
    return hmac.new(fingerprint_key, serialized, hashlib.sha256).hexdigest()


def _receipt(record: PrivateIntake) -> IntakeReceipt:
    return IntakeReceipt(
        tracking_code=record.tracking_code,
        status="received",
        location_decision=record.location_decision,
    )


def _replay_or_conflict(
    record: PrivateIntake,
    request_fingerprint: str,
) -> IntakeReceipt:
    if record.request_fingerprint and not hmac.compare_digest(
        record.request_fingerprint,
        request_fingerprint,
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This submission key was already used for different request details",
        )
    return _receipt(record)


@router.post(
    "/intake",
    response_model=IntakeReceipt,
    status_code=status.HTTP_201_CREATED,
)
def submit_intake(
    submission: IntakeSubmission,
    request: Request,
    db: DatabaseSession,
    idempotency_key: IdempotencyKey,
) -> IntakeReceipt:
    enforce_submission_rate(request)
    assessment = _assess_submission_location(submission)
    request_fingerprint = _request_fingerprint(submission, assessment)

    existing = db.scalar(
        select(PrivateIntake).where(PrivateIntake.idempotency_key == idempotency_key)
    )
    if existing:
        return _replay_or_conflict(existing, request_fingerprint)

    now = datetime.now(UTC)
    _purge_expired_records(db, now)

    for _ in range(5):
        intake = PrivateIntake(
            tracking_code=_tracking_code(submission.need),
            idempotency_key=idempotency_key,
            request_fingerprint=request_fingerprint,
            need=submission.need,
            need_detail=submission.need_detail,
            name_ciphertext=encrypt_pii(submission.name, field="intake.name"),
            email_ciphertext=encrypt_pii(submission.email, field="intake.email"),
            instagram_ciphertext=(
                encrypt_pii(submission.instagram_id, field="intake.instagram")
                if submission.instagram_id
                else None
            ),
            details_ciphertext=encrypt_pii(submission.details, field="intake.details"),
            status="received",
            location_decision=assessment.decision,
            location_accuracy_band=assessment.accuracy_band,
            location_reason_code=assessment.reason_code,
            service_area_policy_version=assessment.policy_version,
            location_checked_at=now,
            created_at=now,
            retention_expires_at=now + timedelta(days=settings.pii_retention_days),
        )
        db.add(intake)
        try:
            db.commit()
            return _receipt(intake)
        except IntegrityError:
            db.rollback()
            existing = db.scalar(
                select(PrivateIntake).where(
                    PrivateIntake.idempotency_key == idempotency_key
                )
            )
            if existing:
                return _replay_or_conflict(existing, request_fingerprint)

    raise RuntimeError("Could not allocate a unique intake tracking code")
