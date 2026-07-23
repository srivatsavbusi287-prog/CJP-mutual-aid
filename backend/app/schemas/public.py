from datetime import datetime

from pydantic import BaseModel


class ServiceArea(BaseModel):
    slug: str
    name: str
    city: str
    state: str
    country_code: str
    timezone: str
    status: str


class Category(BaseModel):
    slug: str
    label: str


class PublicRequest(BaseModel):
    public_code: str
    category: str
    urgency: str
    public_summary: str
    public_description: str
    public_location_label: str
    estimated_cost_min: int
    estimated_cost_max: int
    currency: str
    verification_time: datetime
    verification_attestation: str
    status: str


class ImpactSummary(BaseModel):
    open_needs: int
    fulfilled_this_week: int
    active_volunteers: int
    average_verification_minutes: int
    completion_rate: int
