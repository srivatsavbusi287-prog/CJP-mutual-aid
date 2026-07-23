from datetime import datetime
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.schemas.contact import normalize_instagram_id

NeedType = Literal["meals", "travel", "hygiene", "medicine", "shelter", "mobility"]
LocationDecision = Literal["inside", "outside", "uncertain"]
LocationFallbackReason = Literal[
    "permission-denied",
    "position-unavailable",
    "timeout",
    "unsupported",
    "manual-review",
]

NEED_DETAILS = {
    "meals": {"prepared-meal", "drinking-water", "dry-ration-kit", "infant-food"},
    "travel": {"train-ticket", "bus-ticket", "local-transport", "return-journey"},
    "hygiene": {
        "personal-hygiene-kit",
        "menstrual-care-items",
        "clothing",
        "blanket-bedding",
    },
    "medicine": {
        "prescription-pickup",
        "medicine-cost-support",
        "pharmacy-delivery",
        "appointment-transport",
    },
    "shelter": {
        "emergency-night-shelter",
        "family-shelter",
        "women-safe-shelter",
        "shelter-referral",
    },
    "mobility": {
        "wheelchair-transport",
        "mobility-aid",
        "assisted-travel",
        "volunteer-escort",
    },
}


class LocationEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid")

    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    accuracy_meters: float = Field(ge=0, le=100_000)


class IntakeSubmission(BaseModel):
    model_config = ConfigDict(extra="forbid")

    need: NeedType
    need_detail: str = Field(min_length=3, max_length=50)
    name: str = Field(min_length=2, max_length=120)
    email: str = Field(min_length=5, max_length=254)
    instagram_id: str | None = Field(default=None, max_length=30)
    details: str = Field(default="", max_length=500)
    location: LocationEvidence | None = None
    location_fallback_reason: LocationFallbackReason | None = None
    consent: Literal[True]

    @field_validator("name", "email", "details")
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

    @model_validator(mode="after")
    def validate_need_detail(self) -> Self:
        if self.need_detail not in NEED_DETAILS[self.need]:
            raise ValueError("The specific need does not match the selected category")
        if (self.location is None) == (self.location_fallback_reason is None):
            raise ValueError(
                "Provide either a location reading or a manual-review reason, not both"
            )
        return self


class IntakeReceipt(BaseModel):
    tracking_code: str
    status: Literal["received"]
    location_decision: LocationDecision


class CoordinatorIntake(BaseModel):
    tracking_code: str
    need: str
    need_detail: str
    name: str
    email: str
    instagram_id: str | None
    details: str
    status: str
    location_decision: LocationDecision
    location_accuracy_band: str
    location_reason_code: str
    service_area_policy_version: str
    location_checked_at: datetime | None
    created_at: datetime
    retention_expires_at: datetime
