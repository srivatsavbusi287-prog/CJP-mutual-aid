from app.core.config import settings
from app.core.service_area import assess_location


def test_center_is_inside_service_area() -> None:
    assessment = assess_location(
        latitude=settings.service_area_center_latitude,
        longitude=settings.service_area_center_longitude,
        accuracy_meters=20,
    )

    assert assessment.decision == "inside"
    assert assessment.reason_code == "confirmed-within-radius"


def test_accuracy_overlap_is_uncertain() -> None:
    assessment = assess_location(
        latitude=28.6702,
        longitude=settings.service_area_center_longitude,
        accuracy_meters=250,
    )

    assert assessment.decision == "uncertain"
    assert assessment.reason_code == "accuracy-overlaps-boundary"


def test_missing_location_uses_manual_review() -> None:
    assessment = assess_location(fallback_reason="permission-denied")

    assert assessment.decision == "uncertain"
    assert assessment.accuracy_band == "not-provided"
    assert assessment.reason_code == "location-not-provided:permission-denied"
