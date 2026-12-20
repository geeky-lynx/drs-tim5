import os

import psycopg
import pytest

from backend import create_app
from backend.extensions import db, redis_client

ADMIN_URL = os.getenv("TEST_ADMIN_URL", "postgresql://drs:drs@localhost:5432/postgres")
TEST_DB = "drs_test"


@pytest.fixture(scope="session")
def app():
    with psycopg.connect(ADMIN_URL, autocommit=True) as connection:
        connection.execute(f"DROP DATABASE IF EXISTS {TEST_DB} WITH (FORCE)")
        connection.execute(f"CREATE DATABASE {TEST_DB}")

    base = ADMIN_URL.rsplit("/", 1)[0].replace("postgresql://", "postgresql+psycopg://")
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"{base}/{TEST_DB}",
            "REDIS_URL": os.getenv("TEST_REDIS_URL", "redis://localhost:6379/15"),
            "JWT_SECRET": "samo-za-testove-" * 4,
            "JWT_TTL_SECONDS": 3600,
            "LOGIN_MAX_ATTEMPTS": 3,
            "LOGIN_BLOCK_SECONDS": 900,
            "CORS_ORIGINS": ["http://localhost:5173"],
            # Testovi rade u jednom procesu, pa im ne treba Redis red za WebSocket
            "SOCKETIO_MESSAGE_QUEUE": None,
        }
    )
    with app.app_context():
        db.create_all()
    yield app
    with app.app_context():
        db.engine.dispose()


@pytest.fixture(autouse=True)
def clean_state(app):
    with app.app_context():
        for table in reversed(db.metadata.sorted_tables):
            db.session.execute(table.delete())
        db.session.commit()
        redis_client.client.flushdb()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def user_data():
    return {
        "first_name": "Ana",
        "last_name": "Anić",
        "email": "ana@example.com",
        "password": "planina123",
        "birth_date": "2002-05-14",
        "gender": "zenski",
        "country": "Srbija",
        "street": "Glavna",
        "street_number": "12a",
    }
