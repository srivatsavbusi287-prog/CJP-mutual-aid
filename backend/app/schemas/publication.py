from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class PublishRequestSubmission(BaseModel):
    model_config = ConfigDict(extra="forbid")

    urgency: Literal["routine", "soon", "urgent"]
    public_summary: str = Field(min_length=10, max_length=180)
    public_description: str = Field(min_length=10, max_length=800)
    public_location_label: str = Field(min_length=2, max_length=120)
    estimated_cost_min: int = Field(ge=0, le=10_000_000)
    estimated_cost_max: int = Field(ge=0, le=10_000_000)
    currency: str = Field(default="INR", pattern=r"^[A-Z]{3}$")
    verification_attestation: str = Field(min_length=5, max_length=180)

    @model_validator(mode="after")
    def validate_cost_band(self) -> "PublishRequestSubmission":
        if self.estimated_cost_max < self.estimated_cost_min:
            raise ValueError("Maximum estimated cost must be at least the minimum")
        return self


class PublishedRequestReceipt(BaseModel):
    public_code: str
    status: Literal["published"]
    verification_time: datetime


class NotificationRetryReceipt(BaseModel):
    queued: int
