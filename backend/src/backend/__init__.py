from flask import Flask

from backend.config import load_config
from backend.errors import register_error_handlers
from backend.extensions import db, migrate, redis_client
from backend.hiking.routes import hiking_bp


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

    from backend.users.routes import users_bp, admin_bp
    #connecitng API routes with FLASK - /api/users
    app.register_blueprint(users_bp, url_prefix="/api/users")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    app.register_blueprint(hiking_bp, url_prefix="/api/hiking")
    
    return app


def main() -> None:
    create_app().run(port=5000)
