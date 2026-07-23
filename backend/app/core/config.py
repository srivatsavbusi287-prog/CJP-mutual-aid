import base64
import re
from functools import cached_property
from typing import Literal

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "CJP Mutual-Aid API"
    app_version: str = "0.1.0"
    api_prefix: str = "/api/v1"
    environment: Literal["development", "test", "production"] = "development"
    database_url: str = "sqlite:///./cjp_dev.db"
    allowed_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    allowed_origin_regex: str | None = None
    coordinator_api_key: str = Field(default="", repr=False)
    pii_encryption_key: str = Field(default="", repr=False)
    pii_retention_days: int = Field(default=90, ge=1, le=730)
    submission_rate_limit: int = Field(default=10, ge=1, le=1000)
    submission_rate_window_seconds: int = Field(default=60, ge=1, le=3600)
    max_request_bytes: int = Field(default=32_768, ge=1024, le=1_048_576)
    trust_proxy_headers: bool = False
    service_area_center_latitude: float = Field(default=28.625278, ge=-90, le=90)
    service_area_center_longitude: float = Field(default=77.216111, ge=-180, le=180)
    service_area_radius_meters: int = Field(default=5_000, ge=100, le=100_000)
    service_area_policy_version: str = Field(
        default="jantar-mantar-provisional-v1",
        min_length=3,
        max_length=64,
        pattern=r"^[a-z0-9._-]+$",
    )
    smtp_host: str = ""
    smtp_port: int = Field(default=587, ge=1, le=65535)
    smtp_username: str = Field(default="", repr=False)
    smtp_password: str = Field(default="", repr=False)
    smtp_from_email: str = ""
    smtp_starttls: bool = True
    smtp_use_ssl: bool = False
    smtp_timeout_seconds: int = Field(default=10, ge=1, le=60)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("allowed_origin_regex")
    @classmethod
    def validate_origin_regex(cls, value: str | None) -> str | None:
        if not value:
            return None
        re.compile(value)
        return value

    @model_validator(mode="after")
    def validate_production_settings(self) -> "Settings":
        if self.environment != "production":
            return self

        missing = [
            name
            for name, value in (
                ("ALLOWED_ORIGINS", self.allowed_origins),
                ("COORDINATOR_API_KEY", self.coordinator_api_key),
                ("PII_ENCRYPTION_KEY", self.pii_encryption_key),
                ("SMTP_HOST", self.smtp_host),
                ("SMTP_FROM_EMAIL", self.smtp_from_email),
            )
            if not value
        ]
        if missing:
            raise ValueError(f"Missing required production settings: {', '.join(missing)}")
        if self.database_url.startswith("sqlite"):
            raise ValueError("Production DATABASE_URL must point to PostgreSQL")
        if not any(origin.startswith("https://") for origin in self.origins):
            raise ValueError("Production ALLOWED_ORIGINS must include an HTTPS origin")
        if len(self.coordinator_api_key) < 32:
            raise ValueError("COORDINATOR_API_KEY must contain at least 32 characters")
        if bool(self.smtp_host) != bool(self.smtp_from_email):
            raise ValueError("SMTP_HOST and SMTP_FROM_EMAIL must be configured together")
        if bool(self.smtp_username) != bool(self.smtp_password):
            raise ValueError("SMTP_USERNAME and SMTP_PASSWORD must be configured together")
        if self.smtp_starttls and self.smtp_use_ssl:
            raise ValueError("SMTP_STARTTLS and SMTP_USE_SSL cannot both be enabled")
        self.encryption_key
        return self

    @property
    def smtp_configured(self) -> bool:
        return bool(self.smtp_host and self.smtp_from_email)

    @cached_property
    def origins(self) -> list[str]:
        return [origin.strip().rstrip("/") for origin in self.allowed_origins.split(",") if origin.strip()]

    @cached_property
    def sqlalchemy_database_url(self) -> str:
        if self.database_url.startswith("postgresql://"):
            return self.database_url.replace("postgresql://", "postgresql+psycopg://", 1)
        if self.database_url.startswith("postgres://"):
            return self.database_url.replace("postgres://", "postgresql+psycopg://", 1)
        return self.database_url

    @cached_property
    def encryption_key(self) -> bytes:
        if not self.pii_encryption_key:
            if self.environment == "production":
                raise ValueError("PII_ENCRYPTION_KEY is required in production")
            return b"\0" * 32

        try:
            key = base64.urlsafe_b64decode(self.pii_encryption_key)
        except (ValueError, TypeError) as exc:
            raise ValueError("PII_ENCRYPTION_KEY must be URL-safe base64") from exc
        if len(key) != 32:
            raise ValueError("PII_ENCRYPTION_KEY must decode to exactly 32 bytes")
        return key


settings = Settings()
