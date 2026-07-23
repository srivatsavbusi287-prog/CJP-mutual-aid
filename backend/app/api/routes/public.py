from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import PublishedRequest
from app.db.session import get_db
from app.schemas.public import Category, ImpactSummary, PublicRequest, ServiceArea

router = APIRouter()
DatabaseSession = Annotated[Session, Depends(get_db)]

SERVICE_AREAS = [
    ServiceArea(
        slug="jantar-mantar",
        name="Jantar Mantar",
        city="New Delhi",
        state="Delhi",
        country_code="IN",
        timezone="Asia/Kolkata",
        status="active",
    )
]

CATEGORIES = [
    Category(slug="meals", label="Prepared meals and drinking water"),
    Category(slug="travel", label="Train and bus tickets"),
    Category(slug="hygiene", label="Hygiene supplies and clothing"),
]

SEED_REQUESTS = [
    PublicRequest(
        public_code="CJP-FOOD-7K2M",
        category="Meals",
        urgency="urgent",
        public_summary="Prepared meals for two adults and one child",
        public_description=(
            "Needed before evening. Exact location stays private until a safe handoff."
        ),
        public_location_label="Jantar Mantar",
        estimated_cost_min=250,
        estimated_cost_max=450,
        currency="INR",
        verification_time="2026-07-22T18:10:00+05:30",
        verification_attestation="Verified by trained field volunteer",
        status="published",
    ),
    PublicRequest(
        public_code="CJP-TRAVEL-4N9Q",
        category="Travel",
        urgency="soon",
        public_summary="Bus fare support for same-day onward travel",
        public_description=(
            "Requires verifier oversight and protected coordination after claim approval."
        ),
        public_location_label="Jantar Mantar",
        estimated_cost_min=300,
        estimated_cost_max=900,
        currency="INR",
        verification_time="2026-07-22T17:35:00+05:30",
        verification_attestation="Verified by partner desk",
        status="published",
    ),
    PublicRequest(
        public_code="CJP-HYGIENE-8R1L",
        category="Hygiene",
        urgency="routine",
        public_summary="Hygiene kit for one adult",
        public_description=(
            "Includes soap, sanitary items, and a towel routed through a partner desk."
        ),
        public_location_label="Jantar Mantar",
        estimated_cost_min=180,
        estimated_cost_max=350,
        currency="INR",
        verification_time="2026-07-22T16:20:00+05:30",
        verification_attestation="Verified by trained field volunteer",
        status="published",
    ),
]


def _to_public_request(record: PublishedRequest) -> PublicRequest:
    return PublicRequest(
        public_code=record.public_code,
        category=record.category,
        urgency=record.urgency,
        public_summary=record.public_summary,
        public_description=record.public_description,
        public_location_label=record.public_location_label,
        estimated_cost_min=record.estimated_cost_min,
        estimated_cost_max=record.estimated_cost_max,
        currency=record.currency,
        verification_time=record.verification_time,
        verification_attestation=record.verification_attestation,
        status=record.status,
    )


def _database_requests(db: Session) -> list[PublicRequest]:
    records = db.scalars(
        select(PublishedRequest)
        .where(PublishedRequest.status == "published")
        .order_by(PublishedRequest.created_at.desc())
    )
    return [_to_public_request(record) for record in records]


@router.get("/service-areas", response_model=list[ServiceArea])
def list_service_areas() -> list[ServiceArea]:
    return SERVICE_AREAS


@router.get("/categories", response_model=list[Category])
def list_categories() -> list[Category]:
    return CATEGORIES


@router.get("/requests", response_model=list[PublicRequest])
def list_requests(db: DatabaseSession) -> list[PublicRequest]:
    dynamic_requests = _database_requests(db)
    dynamic_codes = {request.public_code for request in dynamic_requests}
    return dynamic_requests + [
        request for request in SEED_REQUESTS if request.public_code not in dynamic_codes
    ]


@router.get("/requests/{public_code}", response_model=PublicRequest)
def get_request(public_code: str, db: DatabaseSession) -> PublicRequest:
    record = db.scalar(
        select(PublishedRequest).where(
            PublishedRequest.public_code == public_code,
            PublishedRequest.status == "published",
        )
    )
    if record:
        return _to_public_request(record)
    for request in SEED_REQUESTS:
        if request.public_code == public_code:
            return request
    raise HTTPException(status_code=404, detail="Request not found")


@router.get("/impact/summary", response_model=ImpactSummary)
def get_impact_summary(db: DatabaseSession) -> ImpactSummary:
    return ImpactSummary(
        open_needs=len(list_requests(db)),
        fulfilled_this_week=0,
        active_volunteers=0,
        average_verification_minutes=0,
        completion_rate=0,
    )


def public_request_exists(public_code: str, db: Session) -> bool:
    if any(request.public_code == public_code for request in SEED_REQUESTS):
        return True
    return (
        db.scalar(
            select(PublishedRequest.id).where(
                PublishedRequest.public_code == public_code,
                PublishedRequest.status == "published",
            )
        )
        is not None
    )
