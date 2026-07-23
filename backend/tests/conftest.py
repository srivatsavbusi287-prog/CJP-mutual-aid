from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings
from app.core.rate_limit import reset_rate_limits
from app.db.base import Base
from app.db.session import get_db
from app.main import app


@pytest.fixture
def db_session(tmp_path) -> Generator[Session, None, None]:
    database_path = tmp_path / "test.db"
    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(engine)
    testing_session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    with testing_session() as session:
        yield session

    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    original_api_key = settings.coordinator_api_key
    original_smtp_host = settings.smtp_host
    original_smtp_from_email = settings.smtp_from_email
    settings.coordinator_api_key = "test-coordinator-secret"
    settings.smtp_host = "smtp.example.test"
    settings.smtp_from_email = "notifications@cjp.example"
    app.dependency_overrides[get_db] = override_get_db
    reset_rate_limits()

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    settings.coordinator_api_key = original_api_key
    settings.smtp_host = original_smtp_host
    settings.smtp_from_email = original_smtp_from_email
    reset_rate_limits()
