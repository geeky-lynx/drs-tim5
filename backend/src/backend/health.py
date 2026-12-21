from flask import Blueprint
from sqlalchemy import text

from backend.extensions import db, redis_client

health_bp = Blueprint("health", __name__)


@health_bp.get("/health")
def health():
    """Provera da li Engine vidi bazu i Redis (koristi je i Docker healthcheck)."""
    status = {"database": "ok", "redis": "ok"}
    try:
        db.session.execute(text("SELECT 1"))
    except Exception:
        db.session.rollback()
        status["database"] = "error"
    try:
        redis_client.client.ping()
    except Exception:
        status["redis"] = "error"

    healthy = all(value == "ok" for value in status.values())
    return {"status": "ok" if healthy else "error", **status}, 200 if healthy else 503
