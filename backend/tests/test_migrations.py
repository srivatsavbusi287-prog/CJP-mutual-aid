from alembic import command
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from sqlalchemy import create_engine, inspect


def test_migrations_own_schema_creation(tmp_path) -> None:
    database_url = f"sqlite:///{tmp_path / 'migration.db'}"
    config = Config("alembic.ini")
    config.set_main_option("sqlalchemy.url", database_url)

    command.upgrade(config, "head")

    engine = create_engine(database_url)
    with engine.connect() as connection:
        tables = set(inspect(connection).get_table_names())
        intake_columns = {
            column["name"]
            for column in inspect(connection).get_columns("private_intakes")
        }
        offer_columns = {
            column["name"]
            for column in inspect(connection).get_columns("private_help_offers")
        }
        revision = MigrationContext.configure(connection).get_current_revision()

    assert {
        "private_intakes",
        "private_help_offers",
        "published_requests",
        "email_notifications",
        "alembic_version",
    } <= tables
    assert {
        "request_fingerprint",
        "location_decision",
        "location_accuracy_band",
        "location_reason_code",
        "service_area_policy_version",
        "location_checked_at",
        "instagram_ciphertext",
    } <= intake_columns
    assert "instagram_ciphertext" in offer_columns
    assert revision == "20260722_0004"
