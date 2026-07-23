import base64

import pytest

from app.core.config import Settings


def test_production_requires_postgres_and_secrets() -> None:
    with pytest.raises(ValueError, match="Missing required production settings"):
        Settings(environment="production", allowed_origins="")


def test_production_settings_accept_valid_key_and_postgres_url() -> None:
    key = base64.urlsafe_b64encode(b"a" * 32).decode()
    configured = Settings(
        environment="production",
        database_url="postgresql://user:pass@example.test/db",
        allowed_origins="https://cjp.example",
        coordinator_api_key="coordinator-secret-that-is-long-enough",
        pii_encryption_key=key,
        smtp_host="smtp.example.test",
        smtp_from_email="notifications@cjp.example",
    )

    assert configured.sqlalchemy_database_url.startswith("postgresql+psycopg://")
    assert configured.origins == ["https://cjp.example"]
