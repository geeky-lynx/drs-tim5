from flask import Flask

from backend.config import load_config
from backend.errors import register_error_handlers
from backend.extensions import db, migrate, redis_client


def create_app(overrides: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(load_config(overrides))

    db.init_app(app)
    migrate.init_app(app, db)
    redis_client.init_app(app)
    register_error_handlers(app)

    from backend import models  # noqa: F401
    from backend.auth.routes import auth_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    return app


def main() -> None:
    create_app().run(port=5000)
