from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.contact import normalize_instagram_id

SupportType = Literal["fund", "supplies", "delivery", "volunteer"]


class HelpOfferSubmission(BaseModel):
    model_config = ConfigDict(extra="forbid")

    public_code: str = Field(pattern=r"^CJP-[A-Z]+-[A-Z0-9]+$", max_length=40)
    support_type: SupportType
    name: str = Field(min_length=2, max_length=120)
    email: str = Field(min_length=5, max_length=254)
    instagram_id: str | None = Field(default=None, max_length=30)
    message: str = Field(default="", max_length=500)
    consent: Literal[True]

    @field_validator("name", "email", "message")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        local, separator, domain = value.partition("@")
        if not separator or not local or "." not in domain:
            raise ValueError("Enter a valid email address")
        return value.lower()

    @field_validator("instagram_id", mode="before")
    @classmethod
    def validate_instagram_id(cls, value: object) -> str | None:
        return normalize_instagram_id(value)


class HelpOfferReceipt(BaseModel):
    reference_code: str
    status: Literal["received"]
    notification_status: Literal["queued", "sent", "failed", "not-available"]


class CoordinatorHelpOffer(BaseModel):
    reference_code: str
    public_code: str
    support_type: str
    name: str
    email: str
    instagram_id: str | None
    message: str
    status: str
    created_at: datetime
    retention_expires_at: datetime
    notification_status: str
