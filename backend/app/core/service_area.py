from dataclasses import dataclass
from math import asin, cos, radians, sin, sqrt
from typing import Literal

from app.core.config import settings

LocationDecision = Literal["inside", "outside", "uncertain"]
AccuracyBand = Literal["precise", "moderate", "coarse", "not-provided"]


@dataclass(frozen=True)
class LocationAssessment:
    decision: LocationDecision
    accuracy_band: AccuracyBand
    reason_code: str
    policy_version: str


def _distance_meters(
    latitude: float,
    longitude: float,
    center_latitude: float,
    center_longitude: float,
) -> float:
    earth_radius_meters = 6_371_008.8
    latitude_delta = radians(center_latitude - latitude)
    longitude_delta = radians(center_longitude - longitude)
    start_latitude = radians(latitude)
    end_latitude = radians(center_latitude)

    haversine = (
        sin(latitude_delta / 2) ** 2
        + cos(start_latitude) * cos(end_latitude) * sin(longitude_delta / 2) ** 2
    )
    return 2 * earth_radius_meters * asin(min(1, sqrt(haversine)))


def _accuracy_band(accuracy_meters: float) -> AccuracyBand:
    if accuracy_meters <= 100:
        return "precise"
    if accuracy_meters <= 1_000:
        return "moderate"
    return "coarse"


def assess_location(
    *,
    latitude: float | None = None,
    longitude: float | None = None,
    accuracy_meters: float | None = None,
    fallback_reason: str | None = None,
) -> LocationAssessment:
    if latitude is None or longitude is None or accuracy_meters is None:
        return LocationAssessment(
            decision="uncertain",
            accuracy_band="not-provided",
            reason_code=f"location-not-provided:{fallback_reason or 'unknown'}",
            policy_version=settings.service_area_policy_version,
        )

    distance = _distance_meters(
        latitude,
        longitude,
        settings.service_area_center_latitude,
        settings.service_area_center_longitude,
    )
    radius = settings.service_area_radius_meters
    band = _accuracy_band(accuracy_meters)

    if distance + accuracy_meters <= radius:
        decision: LocationDecision = "inside"
        reason_code = "confirmed-within-radius"
    elif distance - accuracy_meters > radius:
        decision = "outside"
        reason_code = "confirmed-outside-radius"
    else:
        decision = "uncertain"
        reason_code = "accuracy-overlaps-boundary"

    return LocationAssessment(
        decision=decision,
        accuracy_band=band,
        reason_code=reason_code,
        policy_version=settings.service_area_policy_version,
    )
