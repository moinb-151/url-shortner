import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from config.config import settings
from config.main import app
from config.session import get_db, get_test_db


@pytest.fixture(scope="session", autouse=True)
def migrate_test_db():
    alembic_cfg = Config("alembic.ini")
    alembic_cfg.set_main_option(
        "sqlalchemy.url",
        settings.TEST_DATABASE_URL.replace("%", "%%"),
    )

    command.upgrade(alembic_cfg, "head")


@pytest.fixture
def client():
    original_override = app.dependency_overrides.get(get_db)

    app.dependency_overrides[get_db] = get_test_db

    with TestClient(app, base_url="http://localhost") as test_client:
        yield test_client

    if original_override is None:
        app.dependency_overrides.pop(get_db, None)
    else:
        app.dependency_overrides[get_db] = original_override
