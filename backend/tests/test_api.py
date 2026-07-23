from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.email import EmailDeliveryError
from app.db.models import EmailNotification, PrivateHelpOffer, PrivateIntake

INTAKE = {
    "need": "meals",
    "need_detail": "prepared-meal",
    "name": "Asha Example",
    "email": "asha@example.com",
    "instagram_id": "@Asha.Aid",
    "details": "Two meals before evening",
    "location": None,
    "location_fallback_reason": "manual-review",
    "consent": True,
}

OFFER = {
    "public_code": "CJP-FOOD-7K2M",
    "support_type": "supplies",
    "name": "Ravi Helper",
    "email": "ravi@example.com",
    "instagram_id": "@Ravi.Helps",
    "message": "Available at 5 PM",
    "consent": True,
}

PUBLICATION = {
    "urgency": "urgent",
    "public_summary": "Prepared meals for two adults",
    "public_description": "Needed before evening through a protected handoff.",
    "public_location_label": "Jantar Mantar",
    "estimated_cost_min": 250,
    "estimated_cost_max": 450,
    "currency": "INR",
    "verification_attestation": "Verified by trained field volunteer",
}


def test_health_and_database_readiness(client: TestClient) -> None:
    assert client.get("/api/v1/health").json() == {"status": "ok"}
    assert client.get("/api/v1/ready").json() == {
        "status": "ready",
        "database": "ok",
    }


def test_cors_allows_local_and_rejects_unknown_origin(client: TestClient) -> None:
    headers = {
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "content-type,idempotency-key",
    }
    local = client.options(
        "/api/v1/intake",
        headers={**headers, "Origin": "http://localhost:3000"},
    )
    unknown = client.options(
        "/api/v1/intake",
        headers={**headers, "Origin": "https://malicious.example"},
    )

    assert local.status_code == 200
    assert local.headers["access-control-allow-origin"] == "http://localhost:3000"
    assert unknown.status_code == 400
    assert "access-control-allow-origin" not in unknown.headers


def test_intake_is_encrypted_idempotent_and_coordinator_protected(
    client: TestClient,
    db_session: Session,
) -> None:
    headers = {"Idempotency-Key": "intake-test-0001"}
    first = client.post("/api/v1/intake", json=INTAKE, headers=headers)
    second = client.post("/api/v1/intake", json=INTAKE, headers=headers)

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json() == second.json()
    assert first.json()["location_decision"] == "uncertain"

    stored = db_session.scalar(select(PrivateIntake))
    assert stored is not None
    assert "Asha" not in stored.name_ciphertext
    assert "asha@example.com" not in stored.email_ciphertext
    assert stored.instagram_ciphertext is not None
    assert "asha.aid" not in stored.instagram_ciphertext

    assert client.get("/api/v1/admin/intakes").status_code == 401
    admin = client.get(
        "/api/v1/admin/intakes",
        headers={"Authorization": "Bearer test-coordinator-secret"},
    )
    assert admin.status_code == 200
    assert admin.json()[0]["email"] == "asha@example.com"
    assert admin.json()[0]["instagram_id"] == "asha.aid"
    assert admin.json()[0]["location_decision"] == "uncertain"
    assert "latitude" not in admin.text
    assert "longitude" not in admin.text
    assert admin.headers["cache-control"] == "no-store"


def test_intake_requires_idempotency_key(client: TestClient) -> None:
    response = client.post("/api/v1/intake", json=INTAKE)

    assert response.status_code == 422


def test_instagram_id_validation_rejects_profile_urls(client: TestClient) -> None:
    response = client.post(
        "/api/v1/intake",
        json={**INTAKE, "instagram_id": "https://instagram.com/asha"},
        headers={"Idempotency-Key": "intake-invalid-instagram-0001"},
    )

    assert response.status_code == 422


def test_intake_rejects_reused_key_with_changed_payload(client: TestClient) -> None:
    headers = {"Idempotency-Key": "intake-conflict-0001"}
    first = client.post("/api/v1/intake", json=INTAKE, headers=headers)
    changed = client.post(
        "/api/v1/intake",
        json={**INTAKE, "details": "Four meals before evening"},
        headers=headers,
    )

    assert first.status_code == 201
    assert changed.status_code == 409


def test_intake_classifies_location_without_persisting_coordinates(
    client: TestClient,
    db_session: Session,
) -> None:
    inside = client.post(
        "/api/v1/intake",
        json={
            **INTAKE,
            "location": {
                "latitude": 28.625278,
                "longitude": 77.216111,
                "accuracy_meters": 25,
            },
            "location_fallback_reason": None,
        },
        headers={"Idempotency-Key": "intake-location-0001"},
    )
    outside = client.post(
        "/api/v1/intake",
        json={
            **INTAKE,
            "email": "outside@example.com",
            "location": {
                "latitude": 28.700000,
                "longitude": 77.216111,
                "accuracy_meters": 25,
            },
            "location_fallback_reason": None,
        },
        headers={"Idempotency-Key": "intake-location-0002"},
    )

    assert inside.status_code == 201
    assert inside.json()["location_decision"] == "inside"
    assert outside.status_code == 201
    assert outside.json()["location_decision"] == "outside"

    records = list(db_session.scalars(select(PrivateIntake)))
    assert {record.location_decision for record in records} == {"inside", "outside"}
    assert all(not hasattr(record, "latitude") for record in records)
    assert all(not hasattr(record, "longitude") for record in records)


def test_offer_requires_a_real_public_request_and_is_persisted(
    client: TestClient,
    db_session: Session,
) -> None:
    missing = client.post(
        "/api/v1/offers",
        json={**OFFER, "public_code": "CJP-MISSING-0000"},
        headers={"Idempotency-Key": "offer-missing-0001"},
    )
    accepted = client.post(
        "/api/v1/offers",
        json=OFFER,
        headers={"Idempotency-Key": "offer-test-0001"},
    )

    assert missing.status_code == 404
    assert accepted.status_code == 201
    assert accepted.json()["notification_status"] == "not-available"
    stored = db_session.scalar(select(PrivateHelpOffer))
    assert stored is not None
    assert "Ravi" not in stored.name_ciphertext
    assert stored.instagram_ciphertext is not None
    assert "ravi.helps" not in stored.instagram_ciphertext


def test_offer_emails_helper_contact_to_linked_requester_once(
    client: TestClient,
    db_session: Session,
    monkeypatch,
) -> None:
    intake = client.post(
        "/api/v1/intake",
        json=INTAKE,
        headers={"Idempotency-Key": "intake-email-link-0001"},
    )
    published = client.post(
        f"/api/v1/admin/intakes/{intake.json()['tracking_code']}/publish",
        json=PUBLICATION,
        headers={"Authorization": "Bearer test-coordinator-secret"},
    )
    public_code = published.json()["public_code"]
    deliveries: list[dict[str, str]] = []

    def capture_email(*, recipient: str, subject: str, text_body: str) -> None:
        deliveries.append(
            {
                "recipient": recipient,
                "subject": subject,
                "text_body": text_body,
            }
        )

    monkeypatch.setattr("app.core.notifications.send_email", capture_email)
    headers = {"Idempotency-Key": "offer-email-link-0001"}
    first = client.post(
        "/api/v1/offers",
        json={**OFFER, "public_code": public_code},
        headers=headers,
    )
    replay = client.post(
        "/api/v1/offers",
        json={**OFFER, "public_code": public_code},
        headers=headers,
    )

    assert published.status_code == 201
    assert first.status_code == 201
    assert first.json()["notification_status"] == "queued"
    assert replay.status_code == 201
    assert replay.json()["notification_status"] == "sent"
    assert len(deliveries) == 1
    assert deliveries[0]["recipient"] == "asha@example.com"
    assert "ravi@example.com" in deliveries[0]["text_body"]
    assert "Ravi Helper" in deliveries[0]["text_body"]
    assert "Requester Instagram: @asha.aid" in deliveries[0]["text_body"]
    assert "Helper Instagram: @ravi.helps" in deliveries[0]["text_body"]

    notification = db_session.scalar(select(EmailNotification))
    assert notification is not None
    db_session.refresh(notification)
    assert notification.status == "sent"
    assert notification.attempts == 1
    assert "asha@example.com" not in notification.recipient_ciphertext
    assert "ravi@example.com" not in notification.payload_ciphertext
    assert "asha.aid" not in notification.payload_ciphertext
    assert "ravi.helps" not in notification.payload_ciphertext


def test_failed_offer_email_is_retained_and_can_be_retried(
    client: TestClient,
    db_session: Session,
    monkeypatch,
) -> None:
    intake = client.post(
        "/api/v1/intake",
        json={**INTAKE, "email": "retry@example.com"},
        headers={"Idempotency-Key": "intake-email-retry-0001"},
    )
    published = client.post(
        f"/api/v1/admin/intakes/{intake.json()['tracking_code']}/publish",
        json=PUBLICATION,
        headers={"Authorization": "Bearer test-coordinator-secret"},
    )

    def fail_email(*, recipient: str, subject: str, text_body: str) -> None:
        raise EmailDeliveryError("test delivery failure")

    monkeypatch.setattr("app.core.notifications.send_email", fail_email)
    accepted = client.post(
        "/api/v1/offers",
        json={**OFFER, "public_code": published.json()["public_code"]},
        headers={"Idempotency-Key": "offer-email-retry-0001"},
    )

    assert accepted.status_code == 201
    notification = db_session.scalar(select(EmailNotification))
    assert notification is not None
    db_session.refresh(notification)
    assert notification.status == "failed"
    assert notification.attempts == 1

    monkeypatch.setattr(
        "app.core.notifications.send_email",
        lambda **kwargs: None,
    )
    retry = client.post(
        "/api/v1/admin/notifications/retry",
        headers={"Authorization": "Bearer test-coordinator-secret"},
    )

    assert retry.status_code == 200
    assert retry.json() == {"queued": 1}
    db_session.refresh(notification)
    assert notification.status == "sent"
    assert notification.attempts == 2


def test_security_headers_and_request_size_limit(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    oversized = client.post(
        "/api/v1/intake",
        content=b"{}",
        headers={"Content-Length": "999999"},
    )

    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert oversized.status_code == 413
