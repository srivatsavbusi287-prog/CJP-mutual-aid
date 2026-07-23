from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


def utc_now() -> datetime:
    return datetime.now(UTC)


class PrivateIntake(Base):
    __tablename__ = "private_intakes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    tracking_code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    idempotency_key: Mapped[str | None] = mapped_column(String(128), unique=True)
    request_fingerprint: Mapped[str | None] = mapped_column(String(64))
    need: Mapped[str] = mapped_column(String(32), nullable=False)
    need_detail: Mapped[str] = mapped_column(String(64), nullable=False)
    name_ciphertext: Mapped[str] = mapped_column(Text, nullable=False)
    email_ciphertext: Mapped[str] = mapped_column(Text, nullable=False)
    instagram_ciphertext: Mapped[str | None] = mapped_column(Text)
    details_ciphertext: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="received")
    location_decision: Mapped[str] = mapped_column(
        String(16), nullable=False, default="uncertain"
    )
    location_accuracy_band: Mapped[str] = mapped_column(
        String(16), nullable=False, default="not-provided"
    )
    location_reason_code: Mapped[str] = mapped_column(
        String(64), nullable=False, default="legacy-unassessed"
    )
    service_area_policy_version: Mapped[str] = mapped_column(
        String(64), nullable=False, default="legacy"
    )
    location_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
    retention_expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = (
        Index("ix_private_intakes_created_at", "created_at"),
        Index("ix_private_intakes_retention_expires_at", "retention_expires_at"),
    )


class PrivateHelpOffer(Base):
    __tablename__ = "private_help_offers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    reference_code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    idempotency_key: Mapped[str | None] = mapped_column(String(128), unique=True)
    request_fingerprint: Mapped[str] = mapped_column(String(64), nullable=False)
    public_code: Mapped[str] = mapped_column(String(64), nullable=False)
    support_type: Mapped[str] = mapped_column(String(32), nullable=False)
    name_ciphertext: Mapped[str] = mapped_column(Text, nullable=False)
    email_ciphertext: Mapped[str] = mapped_column(Text, nullable=False)
    instagram_ciphertext: Mapped[str | None] = mapped_column(Text)
    message_ciphertext: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="received")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
    retention_expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = (
        Index("ix_private_help_offers_created_at", "created_at"),
        Index("ix_private_help_offers_retention_expires_at", "retention_expires_at"),
    )


class PublishedRequest(Base):
    __tablename__ = "published_requests"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    intake_id: Mapped[str] = mapped_column(
        ForeignKey("private_intakes.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    public_code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    category: Mapped[str] = mapped_column(String(32), nullable=False)
    urgency: Mapped[str] = mapped_column(String(16), nullable=False)
    public_summary: Mapped[str] = mapped_column(String(180), nullable=False)
    public_description: Mapped[str] = mapped_column(Text, nullable=False)
    public_location_label: Mapped[str] = mapped_column(String(120), nullable=False)
    estimated_cost_min: Mapped[int] = mapped_column(Integer, nullable=False)
    estimated_cost_max: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="INR")
    verification_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    verification_attestation: Mapped[str] = mapped_column(String(180), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="published")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )

    __table_args__ = (
        Index("ix_published_requests_status_created_at", "status", "created_at"),
    )


class EmailNotification(Base):
    __tablename__ = "email_notifications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    offer_id: Mapped[str] = mapped_column(
        ForeignKey("private_help_offers.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    recipient_ciphertext: Mapped[str] = mapped_column(Text, nullable=False)
    payload_ciphertext: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="pending")
    attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    last_error: Mapped[str | None] = mapped_column(String(120))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    __table_args__ = (
        Index("ix_email_notifications_status_created_at", "status", "created_at"),
    )
